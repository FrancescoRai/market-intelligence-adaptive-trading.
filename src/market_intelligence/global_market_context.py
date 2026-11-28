"""Point-in-time global context from normalized, local cross-market snapshots.

No remote feed is fetched and no direction/correlation is inferred. Every source
record remains identifiable, cutoff-filtered and explicit about unassessed freshness.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math
from pathlib import Path

DOMAINS=("equities","rates","central_banks","macro","options","positioning","intermarket",
         "news_geopolitics","sentiment","commodities","crypto")
SCHEMA_VERSION="global-market-context/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timestamp must be ISO string")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)


def _reject_constant(value):
    raise ValueError("non-finite JSON constant is not accepted: "+str(value))


def _reject_duplicate_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key: "+str(key))
        result[key]=value
    return result


def _hash(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),
      ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def load_domain_snapshots(root:Path,as_of:str):
    cutoff=_utc(as_of);domains={};issues=[]
    for domain in DOMAINS:
        folder=root/domain
        files=sorted(folder.glob("*.json")) if folder.exists() else []
        records=[];seen_ids=set()
        for path in files:
            try:
                payload=json.loads(path.read_text(encoding="utf-8"),parse_constant=_reject_constant,object_pairs_hook=_reject_duplicate_pairs)
                items=payload.get("observations",[]) if isinstance(payload,dict) else None
                if not isinstance(items,list):
                    raise ValueError("observations must be a list")
                for index,item in enumerate(items):
                    if not isinstance(item,dict):
                        issues.append({"domain":domain,"file":path.name,"index":index,"reason":"OBSERVATION_NOT_OBJECT"})
                        continue
                    identity=item.get("observation_id")
                    identity_status="EXPLICIT"
                    if not isinstance(identity,str) or not identity.strip():
                        identity_payload={"domain":domain,"file":path.name,"index":index,"record":item}
                        identity="derived_"+_hash(identity_payload)[:24]
                        identity_status="DERIVED_FROM_IMMUTABLE_SOURCE_ROW"
                    if identity in seen_ids:
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"DUPLICATE_OBSERVATION_ID"})
                        continue
                    source=item.get("source")
                    if not isinstance(source,str) or not source.strip():
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"MISSING_SOURCE"})
                        continue
                    try:
                        available=_utc(item.get("available_at"))
                        observed=_utc(item.get("observed_at"))
                    except (TypeError,ValueError) as exc:
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"INVALID_TIMESTAMP","detail":str(exc)})
                        continue
                    if available>cutoff:
                        continue
                    if observed>cutoff or observed>available:
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"OBSERVATION_TIME_ORDER_INVALID"})
                        continue
                    values=item.get("values")
                    if not isinstance(values,dict):
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"VALUES_NOT_OBJECT"})
                        continue
                    try:
                        json.dumps(values,ensure_ascii=False,allow_nan=False)
                    except (TypeError,ValueError):
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"VALUES_NOT_CANONICAL_JSON"})
                        continue
                    provenance=item.get("provenance")
                    provenance_status="EXPLICIT"
                    if not isinstance(provenance,str) or not provenance.strip():
                        provenance=path.name
                        provenance_status="FILE_NAME_FALLBACK"
                    max_age=item.get("max_age_seconds")
                    if max_age is None:
                        freshness_status="FRESHNESS_UNASSESSED"
                    elif isinstance(max_age,bool) or not isinstance(max_age,(int,float)) or not math.isfinite(float(max_age)) or max_age<=0:
                        issues.append({"domain":domain,"file":path.name,"index":index,"observation_id":identity,"reason":"INVALID_MAX_AGE_POLICY"})
                        continue
                    else:
                        age=(cutoff-available).total_seconds()
                        freshness_status="FRESH" if age<=float(max_age) else "STALE"
                    records.append({
                        "observation_id":identity,"observation_id_status":identity_status,"source":source.strip(),
                        "observed_at":observed.isoformat(),"available_at":available.isoformat(),
                        "age_seconds":(cutoff-available).total_seconds(),
                        "freshness_status":freshness_status,"max_age_seconds":max_age,
                        "values":values,"provenance":provenance,
                        "provenance_status":provenance_status,
                    })
                    seen_ids.add(identity)
            except (OSError,ValueError,TypeError,json.JSONDecodeError) as exc:
                issues.append({"domain":domain,"file":path.name,"error":str(exc)})
        records.sort(key=lambda x:(x["available_at"],str(x["source"]),str(x["observation_id"])))
        domains[domain]={
            "status":"AVAILABLE" if records else "NOT_AVAILABLE","count":len(records),
            "records":records,"latest_available_at":records[-1]["available_at"] if records else None,
            "freshness_assessed_count":sum(1 for row in records if row["freshness_status"] in {"FRESH","STALE"}),
            "stale_count":sum(1 for row in records if row["freshness_status"]=="STALE"),
            "freshness_unassessed_count":sum(1 for row in records if row["freshness_status"]=="FRESHNESS_UNASSESSED"),
            "provenance_fallback_count":sum(1 for row in records if row["provenance_status"]!="EXPLICIT"),
            "derived_identity_count":sum(1 for row in records if row["observation_id_status"]!="EXPLICIT"),
        }
    total=sum(x["count"] for x in domains.values())
    payload={
        "schema_version":SCHEMA_VERSION,"as_of":cutoff.isoformat(),"domains":domains,
        "coverage":{
            "configured_domains":len(DOMAINS),
            "available_domains":sum(1 for item in domains.values() if item["count"]),
            "observation_count":total,
            "missing_domains":[domain for domain,item in domains.items() if not item["count"]],
            "issues":issues,
            "stale_observation_count":sum(x["stale_count"] for x in domains.values()),
            "freshness_unassessed_count":sum(x["freshness_unassessed_count"] for x in domains.values()),
            "provenance_fallback_count":sum(x["provenance_fallback_count"] for x in domains.values()),
            "derived_identity_count":sum(x["derived_identity_count"] for x in domains.values()),
        },
        "status":"AVAILABLE" if total else "INSUFFICIENT_DATA",
        "limitations":[
            "Snapshots are locally supplied; no external feeds are fetched here.",
            "Coverage is not a confidence score or market-direction vote.",
            "Records after as_of are excluded based on available_at.",
            "Freshness is assessed only when a positive source-specific max_age_seconds is supplied; no universal stale threshold is invented.",
            "Missing explicit provenance is labelled FILE_NAME_FALLBACK and is not promoted to full source provenance.",
        ],
    }
    payload["context_hash"]=_hash(payload)
    return payload


def build_global_market_context(root:Path,*,as_of:str):
    return load_domain_snapshots(Path(root),as_of)
