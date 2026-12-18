"""Validated provider-supplied options-chain snapshots; no dealer-side inference."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math, urllib.parse
from pathlib import Path

SCHEMA="options-chain-snapshot/0.1.0"
class OptionsSnapshotError(ValueError): pass

def _time(value,label):
    if not isinstance(value,str) or not value.strip(): raise OptionsSnapshotError(label+" must be timezone-aware ISO timestamp")
    try: stamp=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise OptionsSnapshotError(label+" invalid") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None: raise OptionsSnapshotError(label+" must be timezone-aware")
    return stamp.astimezone(timezone.utc)

def _number(value,label,*,minimum=None):
    if isinstance(value,bool): raise OptionsSnapshotError(label+" must be numeric")
    try: number=float(value)
    except (TypeError,ValueError,OverflowError) as exc: raise OptionsSnapshotError(label+" must be numeric") from exc
    if not math.isfinite(number) or (minimum is not None and number<minimum): raise OptionsSnapshotError(label+" outside accepted range")
    return number

def validate_options_snapshot(payload, *, received_at=None):
    if not isinstance(payload,dict) or payload.get("schema_version")!="options-chain-input/0.1.0": raise OptionsSnapshotError("unsupported options-chain input schema")
    required=("provider_id","source_url","instrument","underlying_symbol","venue","product_type","currency","multiplier","settlement","as_of","contracts")
    if any(not isinstance(payload.get(k),str) or not payload[k].strip() for k in required if k not in {"multiplier","contracts"}): raise OptionsSnapshotError("required source/product identity is missing")
    if not isinstance(payload.get("contracts"),list): raise OptionsSnapshotError("contracts must be a list")
    instrument=payload["instrument"].strip().upper()
    if urllib.parse.urlparse(payload["source_url"]).scheme!="https": raise OptionsSnapshotError("source_url must use HTTPS")
    as_of=_time(payload["as_of"],"as_of")
    observed=_time(received_at or datetime.now(timezone.utc).isoformat(),"received_at")
    if as_of>observed: raise OptionsSnapshotError("snapshot as_of is after received_at")
    multiplier=_number(payload["multiplier"],"multiplier",minimum=0.0000001)
    rows=[];ids=set();expiry_totals={};strike_totals={};greek_rows=0
    for row in payload["contracts"]:
        if not isinstance(row,dict): raise OptionsSnapshotError("contract must be an object")
        cid=row.get("contract_id")
        if not isinstance(cid,str) or not cid.strip() or cid in ids: raise OptionsSnapshotError("contract_id missing or duplicated")
        ids.add(cid)
        expiry=row.get("expiry")
        try: expiry_date=datetime.fromisoformat(expiry).date().isoformat()
        except (TypeError,ValueError) as exc: raise OptionsSnapshotError("expiry must be ISO date") from exc
        kind=str(row.get("option_type","")).upper()
        if kind not in {"CALL","PUT"}: raise OptionsSnapshotError("option_type must be CALL or PUT")
        strike=_number(row.get("strike"),"strike",minimum=0.0000001)
        oi=_number(row.get("open_interest"),"open_interest",minimum=0)
        volume=_number(row.get("volume",0),"volume",minimum=0)
        quote_at=_time(row.get("quote_as_of",payload["as_of"]),"quote_as_of")
        if quote_at>as_of: raise OptionsSnapshotError("quote timestamp is after snapshot as_of")
        item={"contract_id":cid,"expiry":expiry_date,"option_type":kind,"strike":strike,"open_interest":oi,"volume":volume,"quote_as_of":quote_at.isoformat().replace("+00:00","Z")}
        for field in ("bid","ask","implied_volatility","delta","gamma","vega","theta","vanna","charm"):
            if row.get(field) is not None: item[field]=_number(row[field],field)
        if item.get("bid") is not None and item.get("ask") is not None and item["ask"]<item["bid"]: raise OptionsSnapshotError("ask must be greater than or equal to bid")
        if item.get("gamma") is not None: greek_rows+=1
        rows.append(item)
        exp=expiry_totals.setdefault(expiry_date,{"CALL":0.0,"PUT":0.0,"contracts":0})
        exp[kind]+=oi;exp["contracts"]+=1
        sk=strike_totals.setdefault(strike,{"CALL":0.0,"PUT":0.0})
        sk[kind]+=oi
    greek_model=payload.get("greek_model")
    if greek_rows and (not isinstance(greek_model,str) or not greek_model.strip()): raise OptionsSnapshotError("greek_model required when gamma is supplied")
    normalized={"schema_version":SCHEMA,"provider_id":payload["provider_id"],"source_url":payload["source_url"],
        "instrument":instrument,"underlying_symbol":payload["underlying_symbol"],"venue":payload["venue"],
        "product_type":payload["product_type"],"currency":payload["currency"],"multiplier":multiplier,
        "settlement":payload["settlement"],"as_of":as_of.isoformat().replace("+00:00","Z"),
        "received_at":observed.isoformat().replace("+00:00","Z"),"greek_model":greek_model,
        "contracts":rows,"contract_count":len(rows),"greek_coverage":{"gamma_count":greek_rows,"contract_count":len(rows)},
        "open_interest_by_expiry":[{"expiry":k,**v} for k,v in sorted(expiry_totals.items())],
        "open_interest_by_strike":[{"strike":k,**v} for k,v in sorted(strike_totals.items())],
        "positioning_level":"P1_GREEKS_MODEL_DECLARED" if greek_rows else "P0_OPEN_INTEREST_ONLY",
        "dealer_side":"UNKNOWN","dealer_gamma":"NOT_OBSERVED","gex_status":"NOT_COMPUTED",
        "limitations":["Open interest does not reveal dealer/customer side or net inventory.","Greeks are provider/model-derived and must not be relabeled as observed dealer positioning.","No GEX, gamma flip, hedge flow, or trading signal is inferred.","Underlying product/venue is preserved; contracts across venues and related products are not netted."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    normalized["snapshot_hash"]=hashlib.sha256(json.dumps(normalized,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return normalized

def persist_options_snapshot(snapshot,root):
    if not isinstance(snapshot,dict) or snapshot.get("schema_version")!=SCHEMA: raise OptionsSnapshotError("invalid options snapshot")
    body={k:v for k,v in snapshot.items() if k!="snapshot_hash"}
    digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    if digest!=snapshot.get("snapshot_hash"): raise OptionsSnapshotError("snapshot hash mismatch")
    directory=Path(root).expanduser()/snapshot["instrument"];directory.mkdir(parents=True,exist_ok=True)
    path=directory/(digest+".json");encoded=json.dumps(snapshot,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    if path.exists() and path.read_text(encoding="utf-8")!=encoded: raise OptionsSnapshotError("immutable snapshot collision")
    if not path.exists():
        temp=path.with_suffix(".tmp");temp.write_text(encoded,encoding="utf-8");temp.replace(path)
    return path

def load_options_evidence(root,*,instrument,as_of,limit=20):
    cutoff=_time(as_of,"as_of");base=Path(root).expanduser();snapshots=[];future=0;issues=[]
    if base.exists():
        for path in sorted((base/instrument.upper()).glob("*.json")):
            try:
                row=json.loads(path.read_text(encoding="utf-8"));body={k:v for k,v in row.items() if k!="snapshot_hash"}
                digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
                if row.get("schema_version")!=SCHEMA or row.get("snapshot_hash")!=digest or path.stem!=digest: raise OptionsSnapshotError("snapshot integrity mismatch")
                available=_time(row["received_at"],"received_at")
                snapshot_as_of=_time(row["as_of"],"snapshot as_of")
                if snapshot_as_of>available: raise OptionsSnapshotError("snapshot as_of is after received_at")
                if available>cutoff or snapshot_as_of>cutoff: future+=1;continue
                snapshots.append(row)
            except (OSError,ValueError,TypeError,KeyError,json.JSONDecodeError) as exc: issues.append({"file":path.name,"reason":type(exc).__name__})
    snapshots.sort(key=lambda x:x["received_at"],reverse=True)
    snapshots=snapshots[:limit]
    return {"schema_version":"options-evidence-view/0.1.0","status":"AVAILABLE" if snapshots else "NOT_CONFIGURED","instrument":instrument.upper(),"as_of":as_of,"snapshots":snapshots,"snapshot_count":len(snapshots),"excluded_future":future,"issues":issues,"positioning_interpretation":"OPEN_INTEREST_AND_PROVIDER_GREEKS_ONLY_DEALER_SIDE_UNKNOWN","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
