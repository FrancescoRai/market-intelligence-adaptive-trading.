"""Append-only opportunity observations and cutoff projection."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
SCHEMA="opportunity-history/0.1.0"
def _dt(v):
 if not isinstance(v,str) or not v.strip():raise ValueError("timezone-aware timestamp required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def stable_opportunity_id(instrument,scenario_id,direction):
 if not all(isinstance(x,str) and x.strip() for x in (instrument,scenario_id,direction)):raise ValueError("identity fields required")
 return "OPH-"+_hash({"instrument":instrument.upper(),"scenario_id":scenario_id,"direction":direction.upper()})[:32]
def _append(path,payload):
 path.parent.mkdir(parents=True,exist_ok=True);data=json.dumps(payload,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
 if path.exists():
  if path.read_text(encoding="utf-8")!=data:raise FileExistsError("immutable event collision")
  return
 tmp=path.with_suffix(".tmp");tmp.write_text(data,encoding="utf-8");tmp.replace(path)
def _events(root,oid,cutoff):
 rows=[]
 for p in root.glob(oid+"__*.json"):
  try:
   r=json.loads(p.read_text(encoding="utf-8"))
   if _dt(r["as_of"])<=cutoff:rows.append(r)
  except (OSError,ValueError,KeyError,TypeError,json.JSONDecodeError):continue
 rows.sort(key=lambda r:(r.get("as_of",""),r.get("event_id","")));return rows
def record_opportunity_observations(root,assessment,*,as_of):
 cutoff=_dt(as_of);cutoff_s=cutoff.isoformat().replace("+00:00","Z")
 if not isinstance(assessment,dict):raise ValueError("assessment/cutoff mismatch")
 try:assessment_cutoff=_dt(assessment.get("as_of"))
 except ValueError as exc:raise ValueError("assessment/cutoff mismatch") from exc
 if assessment_cutoff!=cutoff:raise ValueError("assessment/cutoff mismatch")
 root=Path(root);recorded=[];failures=[]
 for item in assessment.get("opportunities",[]):
  if not isinstance(item,dict):continue
  sid=item.get("scenario_id");direction=item.get("direction")
  if not isinstance(sid,str) or direction not in {"BULLISH","BEARISH"}:continue
  oid=stable_opportunity_id(assessment.get("instrument",""),sid,direction);prior=_events(root,oid,cutoff)
  prior_before_cutoff=[r for r in prior if _dt(r.get("as_of"))<cutoff]
  state=prior_before_cutoff[-1].get("state","DETECTED") if prior_before_cutoff else "DETECTED"
  obs={"schema_version":SCHEMA,"event_type":"ASSESSMENT_OBSERVATION","event_id":"OBS-"+_hash({"oid":oid,"cutoff":cutoff_s,"assessment":item.get("opportunity_hash")})[:32],"opportunity_id":oid,"instrument":assessment.get("instrument"),"scenario_id":sid,"direction":direction,"as_of":cutoff_s,"state":state,"classification":item.get("classification"),"score":item.get("score"),"components":item.get("components"),"conflicts":item.get("conflicts",[]),"blockers":item.get("blockers",[]),"trigger":item.get("trigger"),"invalidation":item.get("invalidation"),"source_refs":item.get("evidence_refs",[]),"assessment_hash":item.get("opportunity_hash"),"previous_event_hash":prior_before_cutoff[-1].get("event_hash") if prior_before_cutoff else None}
  obs["event_hash"]=_hash(obs)
  try:
   _append(root/(oid+"__"+obs["event_id"]+".json"),obs);recorded.append({"opportunity_id":oid,"event_id":obs["event_id"],"state":state,"event_hash":obs["event_hash"]})
   desired="BLOCKED" if item.get("blockers") else "REVIEWABLE" if item.get("risk_review_required") else "DEVELOPING"
   if desired!=state:
    tr={"schema_version":SCHEMA,"event_type":"STATE_TRANSITION","event_id":"TR-"+_hash({"oid":oid,"cutoff":cutoff_s,"from":state,"to":desired})[:32],"opportunity_id":oid,"instrument":assessment.get("instrument"),"scenario_id":sid,"direction":direction,"as_of":cutoff_s,"from_state":state,"state":desired,"reason_codes":sorted(set((item.get("blockers") or [])+(item.get("conflicts") or []))),"previous_event_hash":obs["event_hash"]}
    tr["event_hash"]=_hash(tr);_append(root/(oid+"__"+tr["event_id"]+".json"),tr)
  except (OSError,ValueError,TypeError) as e:failures.append({"opportunity_id":oid,"error_type":type(e).__name__})
 return {"schema_version":SCHEMA,"as_of":cutoff_s,"status":"PERSISTED" if not failures else "PARTIAL_OR_BLOCKED","observed_count":len(recorded),"records":recorded,"failures":failures,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
def project_opportunity_history(root,*,as_of):
 cutoff=_dt(as_of);root=Path(root);groups={};errors=[]
 for p in root.glob("OPH-*.json"):
  try:
   r=json.loads(p.read_text(encoding="utf-8"))
   if _dt(r["as_of"])>cutoff:continue
   groups.setdefault(r["opportunity_id"],[]).append(r)
  except (OSError,ValueError,KeyError,TypeError,json.JSONDecodeError):errors.append(p.name)
 output=[]
 for oid,rows in groups.items():
  rows.sort(key=lambda r:(r.get("as_of",""),r.get("event_type",""),r.get("event_id","")))
  obs=[r for r in rows if r.get("event_type")=="ASSESSMENT_OBSERVATION"];trs=[r for r in rows if r.get("event_type")=="STATE_TRANSITION"]
  output.append({"opportunity_id":oid,"state":trs[-1]["state"] if trs else "DETECTED","last_observation":obs[-1] if obs else None,"event_count":len(rows)})
 output.sort(key=lambda x:x["opportunity_id"]);result={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"opportunity_count":len(output),"opportunities":output,"malformed_event_files":sorted(errors),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["projection_hash"]=_hash(result);return result
