"""Unified, deterministic review pipeline over caller-supplied JSON artifacts.

This is a read-only intelligence review. It does not fetch market data, create
forecasts, mutate decision/forecast ledgers, or authorize orders.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json
from .scenario_forecast_consistency import audit_scenario_forecast_consistency
from .operational_integrity_audit import audit_operational_integrity
from .operational_readiness import assess_operational_readiness
from .decision_risk_control import evaluate_decision_risk_control

def _utc(v):
    if not isinstance(v,str): raise ValueError("as_of must be ISO timestamp")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("as_of timezone required")
    return d.astimezone(timezone.utc)
def _canonical(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def run_unified_review(*,as_of,decisions,scenarios,forecasts,risk_reviews=None,operational_inputs=None):
    _utc(as_of)
    for n,v in (("decisions",decisions),("scenarios",scenarios),("forecasts",forecasts)):
        if not isinstance(v,list):raise ValueError(n+" must be list")
    risk_reviews=risk_reviews or {}
    if not isinstance(risk_reviews,dict):raise ValueError("risk_reviews must be mapping keyed by decision_id")
    consistency=audit_scenario_forecast_consistency(as_of=as_of,decisions=decisions,scenarios=scenarios,forecasts=forecasts)
    op=audit_operational_integrity(**(operational_inputs or {}))
    gates=[]
    scenario_by_id={x.get("scenario_id"):x for x in scenarios if isinstance(x,dict)}
    forecast_by_id={x.get("forecast_id"):x for x in forecasts if isinstance(x,dict)}
    for d in decisions:
        if not isinstance(d,dict):continue
        if not isinstance(d.get("decision_at"),str):continue
        try:
            if _utc(d["decision_at"])>_utc(as_of):continue
        except Exception:
            gates.append({"decision_id":d.get("decision_id"),"status":"BLOCKED","blockers":["DECISION_TIMESTAMP_INVALID"],"execution_authorized":False})
            continue
        refs=d.get("forecast_refs",[])
        scenario_refs=[r.get("scenario_id") for r in d.get("scenario_refs",[]) if isinstance(r,dict) and r.get("scenario_id")]
        risk=risk_reviews.get(d.get("decision_id"))
        if not isinstance(risk,dict):
            gates.append({"decision_id":d.get("decision_id"),"status":"BLOCKED","blockers":["RISK_REVIEW_MISSING"],"execution_authorized":False})
            continue
        if not refs or not scenario_refs:
            gates.append({"decision_id":d.get("decision_id"),"status":"BLOCKED","blockers":["SCENARIO_OR_FORECAST_REFERENCE_MISSING"],"execution_authorized":False})
            continue
        for ref in refs:
            fid=ref.get("forecast_id") if isinstance(ref,dict) else None
            f=forecast_by_id.get(fid)
            fscenario=f.get("scenario",{}).get("scenario_id") if isinstance(f,dict) and isinstance(f.get("scenario"),dict) else None
            if not fscenario and isinstance(f,dict) and isinstance(f.get("assumptions"),dict): fscenario=f["assumptions"].get("scenario_id")
            if fscenario and fscenario not in scenario_refs:
                gates.append({"decision_id":d.get("decision_id"),"forecast_id":fid,"status":"BLOCKED","blockers":["FORECAST_SCENARIO_NOT_DECLARED_BY_DECISION"],"execution_authorized":False})
                continue
            sid=fscenario if fscenario in scenario_refs else scenario_refs[0]
            s=scenario_by_id.get(sid)
            if not f or not s:
                gates.append({"decision_id":d.get("decision_id"),"forecast_id":fid,"status":"BLOCKED","blockers":["LINKED_FORECAST_OR_SCENARIO_MISSING"],"execution_authorized":False})
                continue
            fcopy=dict(f);fcopy["scenario_id"]=fscenario
            scopy=dict(s);scopy.setdefault("instrument",d.get("instrument"))
            dcopy=dict(d);dcopy.setdefault("scenario_id",sid)
            gates.append(evaluate_decision_risk_control(as_of=as_of,decision=dcopy,scenario=scopy,forecast=fcopy,risk=risk))
    blockers=[]
    if not gates: blockers.append("NO_ELIGIBLE_DECISION_GATE")
    if consistency["status"]!="PASS":blockers.append("CONSISTENCY_REVIEW_REQUIRED")
    if op["status"]!="PASS":blockers.append("OPERATIONAL_INTEGRITY_FAIL")
    if any(g.get("status")!="REVIEW_REQUIRED" for g in gates):blockers.append("DECISION_GATE_BLOCKED")
    readiness=assess_operational_readiness(as_of=as_of,checks=[
      {"name":"scenario_forecast_consistency","status":"PASS" if consistency["status"]=="PASS" else "FAIL","evidence":consistency["status"]},
      {"name":"operational_integrity","status":"PASS" if op["status"]=="PASS" else "FAIL","evidence":op["status"]},
      {"name":"decision_risk_gates","status":"PASS" if gates and all(g.get("status")=="REVIEW_REQUIRED" for g in gates) else "UNKNOWN","evidence":{"gate_count":len(gates)}},
      {"name":"live_execution","status":"NOT_APPLICABLE","required":False,"evidence":"Disabled by design"},
    ])
    payload={"schema_version":"unified-intelligence-review/0.1.0","as_of":as_of,"decision_count":len(gates),"consistency":consistency,"operational_integrity":op,"decision_gates":gates,"readiness":readiness,"blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers else "REVIEW_ONLY","execution_authorized":False,"order_submission_allowed":False,"live_trading_ready":False,"limitations":["Supplied artifacts only; no market data refresh.","Review output is not a strategy edge, profitability claim, risk certification or execution authorization.","Readiness means review-only and is not paper/live readiness."]}
    payload["report_hash"]=hashlib.sha256(_canonical(payload).encode()).hexdigest()
    return payload

def persist_review_report(report, root):
    """Write report as immutable content-addressed JSON; conflict-safe."""
    if not isinstance(report,dict) or not isinstance(report.get("report_hash"),str):raise ValueError("report hash required")
    body=dict(report);expected=body.pop("report_hash")
    actual=hashlib.sha256(_canonical(body).encode()).hexdigest()
    if actual!=expected:raise ValueError("report hash mismatch")
    p=Path(root)/("review-"+expected+".json");p.parent.mkdir(parents=True,exist_ok=True)
    encoded=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
    if p.exists() and p.read_text(encoding="utf-8")!=encoded:raise RuntimeError("content-address collision or tampering")
    created=not p.exists()
    if created:
        tmp=p.with_suffix(".tmp");tmp.write_text(encoded,encoding="utf-8");tmp.replace(p)
    return {"path":str(p),"report_hash":expected,"created":created,"immutable":True}


def run_review_bundle_file(bundle_path,report_root):
    """Load a strictly JSON review bundle, execute review and persist immutable report."""
    source=Path(bundle_path)
    raw=json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw,dict):raise ValueError("bundle JSON root must be object")
    allowed={"as_of","decisions","scenarios","forecasts","risk_reviews","operational_inputs"}
    unknown=set(raw)-allowed
    if unknown:raise ValueError("unknown bundle fields: "+",".join(sorted(unknown)))
    report=run_unified_review(**raw)
    persistence=persist_review_report(report,report_root)
    return {"report":report,"persistence":persistence}
