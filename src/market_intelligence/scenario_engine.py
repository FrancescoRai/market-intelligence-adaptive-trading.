"""Evidence-grounded scenario assembly; scenarios are hypotheses, not trade instructions."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCENARIO_SCHEMA_VERSION="scenario/0.1.0"
VALID_DIRECTIONS={"BULLISH","BEARISH","NEUTRAL","CONDITIONAL"}

def _utc(value,field):
    if not isinstance(value,str) or not value.strip(): raise ValueError(f"{field} must be an ISO timestamp")
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{field} is invalid ISO timestamp") from exc
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError(f"{field} must be timezone-aware")
    return dt.astimezone(timezone.utc)

def _canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)

def validate_scenario(scenario,*,as_of):
    cutoff=_utc(as_of,"as_of")
    if not isinstance(scenario,dict): raise ValueError("scenario must be an object")
    result=dict(scenario); result["schema_version"]=result.get("schema_version",SCENARIO_SCHEMA_VERSION)
    if result["schema_version"]!=SCENARIO_SCHEMA_VERSION: raise ValueError("Unsupported scenario schema")
    for f in ("scenario_id","instrument","hypothesis","statement"):
        if not isinstance(result.get(f),str) or not result[f].strip(): raise ValueError(f"{f} must be non-empty")
    result["hypothesis"]=result["hypothesis"].upper()
    if result["hypothesis"] not in VALID_DIRECTIONS: raise ValueError("Unsupported hypothesis direction")
    for f in ("created_at","expires_at"):
        result[f]=_utc(result.get(f),f).isoformat().replace("+00:00","Z")
    created=_utc(result["created_at"],"created_at"); expiry=_utc(result["expires_at"],"expires_at")
    if created>cutoff: raise ValueError("Scenario created after cutoff")
    if expiry<=created: raise ValueError("expires_at must follow created_at")
    for f in ("trigger","invalidation"):
        if not isinstance(result.get(f),(dict,list)) or not result[f]: raise ValueError(f"{f} must be explicit structured conditions")
    refs=result.get("evidence_refs",[])
    if not isinstance(refs,list): raise ValueError("evidence_refs must be a list")
    seen=set(); normalized=[]
    for ref in refs:
        if not isinstance(ref,dict): raise ValueError("evidence_refs must contain objects")
        eid=ref.get("evidence_id")
        if not isinstance(eid,str) or not eid.strip(): raise ValueError("evidence_id missing")
        if eid in seen: raise ValueError(f"duplicate evidence_id: {eid}")
        seen.add(eid); available=_utc(ref.get("available_at"),"evidence.available_at")
        if available>cutoff: raise ValueError("Evidence unavailable at scenario cutoff")
        normalized.append({**ref,"available_at":available.isoformat().replace("+00:00","Z")})
    result["evidence_refs"]=normalized
    result["status"]=result.get("status","ACTIVE")
    if result["status"] not in {"ACTIVE","INVALIDATED","EXPIRED","RESOLVED","SUPERSEDED"}: raise ValueError("Unsupported scenario status")
    result.setdefault("limitations",[])
    if not isinstance(result["limitations"],list): raise ValueError("limitations must be a list")
    result["content_hash"]=hashlib.sha256(_canonical({k:v for k,v in result.items() if k!="content_hash"}).encode()).hexdigest()
    return result

def build_scenario_set(candidates,*,instrument,as_of):
    if not isinstance(candidates,list) or not candidates: raise ValueError("candidates must be a non-empty list")
    cutoff=_utc(as_of,"as_of"); scenarios=[]; ids=set()
    for item in candidates:
        if not isinstance(item,dict): raise ValueError("candidate must be an object")
        candidate=dict(item)
        if candidate.get("instrument",instrument).upper()!=instrument.upper(): raise ValueError("scenario instrument mismatch")
        candidate["instrument"]=instrument.upper()
        candidate.setdefault("created_at",as_of)
        if not candidate.get("expires_at"): raise ValueError("candidate expiry is required; horizon must not be invented")
        scenario=validate_scenario(candidate,as_of=as_of)
        if scenario["scenario_id"] in ids: raise ValueError("Duplicate scenario_id in scenario set")
        ids.add(scenario["scenario_id"]); scenarios.append(scenario)
    directions={s["hypothesis"] for s in scenarios}
    return {"schema_version":"scenario-set/0.1.0","instrument":instrument.upper(),"as_of":cutoff.isoformat().replace("+00:00","Z"),"scenario_count":len(scenarios),"alternatives_present":len(directions)>1,"scenarios":scenarios,"execution_authorized":False}
