"""Unified deterministic review of caller-supplied artifacts. Review-only."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json
from .scenario_forecast_consistency import audit_scenario_forecast_consistency
from .operational_integrity_audit import audit_operational_integrity
from .operational_readiness import assess_operational_readiness
from .decision_risk_control import evaluate_decision_risk_control
def _utc(v):
 if not isinstance(v,str): raise ValueError("timestamp must be ISO timestamp")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _canonical(v): return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def run_unified_review(*,as_of,decisions,scenarios,forecasts,risk_reviews=None,operational_inputs=None):
 cutoff=_utc(as_of)
 for n,v in (("decisions",decisions),("scenarios",scenarios),("forecasts",forecasts)):
  if not isinstance(v,list): raise ValueError(n+" must be list")
 risk_reviews={} if risk_reviews is None else risk_reviews
 operational_inputs={} if operational_inputs is None else operational_inputs
 if not isinstance(risk_reviews,dict): raise ValueError("risk_reviews must be mapping keyed by decision_id")
 if not isinstance(operational_inputs,dict): raise ValueError("operational_inputs must be object")
 consistency=audit_scenario_forecast_consistency(as_of=as_of,decisions=decisions,scenarios=scenarios,forecasts=forecasts)
 op=audit_operational_integrity(**operational_inputs);\n if not any(operational_inputs.get(k) for k in ("sqlite_paths","required_paths","hash_paths")):\n  op=dict(op);op["status"]="UNKNOWN";op["failures"]=["NO_OPERATIONAL_EVIDENCE_SUPPLIED"];op["limitations"]=list(op.get("limitations",[]))+["No paths or database checks were supplied; empty audit cannot establish integrity."]\n gates=[]
 sm={x.get("scenario_id"):x for x in scenarios if isinstance(x,dict) and isinstance(x.get("scenario_id"),str)}
 fm={x.get("forecast_id"):x for x in forecasts if isinstance(x,dict) and isinstance(x.get("forecast_id"),str)}
 seen=set()
 for d in decisions:
  if not isinstance(d,dict): gates.append({"status":"BLOCKED","blockers":["DECISION_SCHEMA_INVALID"],"execution_authorized":False});continue
  did=d.get("decision_id")
  if not isinstance(did,str) or not did.strip(): gates.append({"status":"BLOCKED","blockers":["DECISION_ID_MISSING"],"execution_authorized":False});continue
  if did in seen: gates.append({"decision_id":did,"status":"BLOCKED","blockers":["DUPLICATE_DECISION_ID"],"execution_authorized":False});continue
  seen.add(did)
  try:
   stamp=d.get("decision_at")
   if not isinstance(stamp,str) or _utc(stamp)>cutoff: continue
  except Exception: gates.append({"decision_id":did,"status":"BLOCKED","blockers":["DECISION_TIMESTAMP_INVALID"],"execution_authorized":False});continue
  refs=d.get("forecast_refs",[])
  sr=[x.get("scenario_id") for x in d.get("scenario_refs",[]) if isinstance(x,dict) and isinstance(x.get("scenario_id"),str)]
  risk=risk_reviews.get(did)
  if not isinstance(risk,dict): gates.append({"decision_id":did,"status":"BLOCKED","blockers":["RISK_REVIEW_MISSING"],"execution_authorized":False});continue
  if not isinstance(refs,list) or not refs or not sr: gates.append({"decision_id":did,"status":"BLOCKED","blockers":["SCENARIO_OR_FORECAST_REFERENCE_MISSING"],"execution_authorized":False});continue
  for ref in refs:
   fid=ref.get("forecast_id") if isinstance(ref,dict) else None;f=fm.get(fid)
   if not isinstance(f,dict): gates.append({"decision_id":did,"forecast_id":fid,"status":"BLOCKED","blockers":["LINKED_FORECAST_MISSING"],"execution_authorized":False});continue
   sid=f.get("scenario_id") or (f.get("scenario",{}).get("scenario_id") if isinstance(f.get("scenario"),dict) else None) or (f.get("assumptions",{}).get("scenario_id") if isinstance(f.get("assumptions"),dict) else None)
   if not isinstance(sid,str) or not sid: gates.append({"decision_id":did,"forecast_id":fid,"status":"BLOCKED","blockers":["FORECAST_SCENARIO_LINK_MISSING"],"execution_authorized":False});continue
   if sid not in sr: gates.append({"decision_id":did,"forecast_id":fid,"status":"BLOCKED","blockers":["FORECAST_SCENARIO_NOT_DECLARED_BY_DECISION"],"execution_authorized":False});continue
   s=sm.get(sid)
   if not s: gates.append({"decision_id":did,"forecast_id":fid,"status":"BLOCKED","blockers":["LINKED_SCENARIO_MISSING"],"execution_authorized":False});continue
   fc=dict(f);fc["scenario_id"]=sid;sc=dict(s);sc.setdefault("instrument",d.get("instrument"));sc.setdefault("scenario_id",sid);dc=dict(d);dc["scenario_id"]=sid
   gates.append(evaluate_decision_risk_control(as_of=as_of,decision=dc,scenario=sc,forecast=fc,risk=risk))
 blockers=[]
 if not gates: blockers.append("NO_ELIGIBLE_DECISION_GATE")
 if consistency.get("status")!="PASS": blockers.append("CONSISTENCY_REVIEW_REQUIRED")
 if op.get("status")!="PASS": blockers.append("OPERATIONAL_INTEGRITY_FAIL")
 if any(g.get("status")!="REVIEW_REQUIRED" for g in gates): blockers.append("DECISION_GATE_BLOCKED")
 readiness=assess_operational_readiness(as_of=as_of,checks=[
 {"name":"scenario_forecast_consistency","status":"PASS" if consistency.get("status")=="PASS" else "FAIL","evidence":consistency.get("status")},
 {"name":"operational_integrity","status":"PASS" if op.get("status")=="PASS" else "FAIL","evidence":op.get("status")},
 {"name":"decision_risk_gates","status":"PASS" if gates and all(g.get("status")=="REVIEW_REQUIRED" for g in gates) else "UNKNOWN","evidence":{"gate_count":len(gates)}},
 {"name":"live_execution","status":"NOT_APPLICABLE","required":False,"evidence":"Disabled by design"}])
 payload={"schema_version":"unified-intelligence-review/0.1.0","as_of":as_of,"decision_count":len(gates),"consistency":consistency,"operational_integrity":op,"decision_gates":gates,"readiness":readiness,"blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers else "REVIEW_ONLY","execution_authorized":False,"order_submission_allowed":False,"live_trading_ready":False,"limitations":["Caller-supplied artifacts only; no data refresh.","Not strategy edge, profitability, risk certification or execution authorization.","Review-only readiness is not paper/live readiness."]}
 payload["report_hash"]=hashlib.sha256(_canonical(payload).encode()).hexdigest();return payload
def persist_review_report(report,root):
 if not isinstance(report,dict) or not isinstance(report.get("report_hash"),str): raise ValueError("report hash required")
 body=dict(report);expected=body.pop("report_hash")
 if hashlib.sha256(_canonical(body).encode()).hexdigest()!=expected: raise ValueError("report hash mismatch")
 p=Path(root)/("review-"+expected+".json");p.parent.mkdir(parents=True,exist_ok=True);encoded=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\\n"
 if p.exists():
  if p.read_text(encoding="utf-8")!=encoded: raise RuntimeError("content-address collision or tampering")
  return {"path":str(p),"report_hash":expected,"created":False,"immutable":True}
 tmp=p.with_name(p.name+"."+expected[:12]+".tmp")
 try:
  tmp.write_text(encoded,encoding="utf-8")
  if p.exists():
   if p.read_text(encoding="utf-8")!=encoded: raise RuntimeError("content-address collision or tampering")
   return {"path":str(p),"report_hash":expected,"created":False,"immutable":True}
  tmp.replace(p)
 finally:
  if tmp.exists(): tmp.unlink()
 return {"path":str(p),"report_hash":expected,"created":True,"immutable":True}
def run_review_bundle_file(bundle_path,report_root):
 raw=json.loads(Path(bundle_path).read_text(encoding="utf-8"))
 if not isinstance(raw,dict): raise ValueError("bundle JSON root must be object")
 allowed={"as_of","decisions","scenarios","forecasts","risk_reviews","operational_inputs"}
 unknown=set(raw)-allowed
 if unknown: raise ValueError("unknown bundle fields: "+",".join(sorted(unknown)))
 report=run_unified_review(**raw);return {"report":report,"persistence":persist_review_report(report,report_root)}
