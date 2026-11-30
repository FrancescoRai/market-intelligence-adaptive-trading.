"""Read-only reconciliation of opportunity selection with shadow decision candidate."""
from __future__ import annotations
import hashlib,json

def _hash(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def reconcile_opportunity_decision(*,opportunity_assessment,decision,as_of):
    if not isinstance(opportunity_assessment,dict) or not isinstance(decision,dict):
        raise ValueError("assessment and decision objects required")
    cutoff=str(as_of)
    oa_cutoff=str(opportunity_assessment.get("as_of",""))
    if oa_cutoff!=cutoff and oa_cutoff:
        return {"schema_version":"opportunity-decision-bridge/0.1.0","as_of":cutoff,"status":"BLOCKED","reason_codes":["ASSESSMENT_CUTOFF_MISMATCH"],"decision_id":decision.get("decision_id"),"execution_authorized":False}
    selected=opportunity_assessment.get("selected_opportunity_id")
    scenario_id=decision.get("selected_scenario_id")
    row=next((x for x in opportunity_assessment.get("opportunities",[]) if isinstance(x,dict) and x.get("opportunity_id")==selected),None)
    reasons=[]
    if decision.get("classification")!="TRADE_CANDIDATE":reasons.append("DECISION_NOT_TRADE_CANDIDATE")
    if not selected or not isinstance(row,dict):reasons.append("NO_SELECTED_OPPORTUNITY")
    if row and row.get("scenario_id")!=scenario_id:reasons.append("OPPORTUNITY_SCENARIO_MISMATCH")
    if row and row.get("classification") in {"BLOCKED","INCOMPLETE","CONFLICTED","NO_OPPORTUNITY"}:reasons.append("OPPORTUNITY_CLASS_NOT_REVIEWABLE")
    if row and row.get("blockers"):reasons.extend("OPPORTUNITY_BLOCKER:"+x for x in row["blockers"])
    if row and row.get("conflicts"):reasons.extend("OPPORTUNITY_CONFLICT:"+x for x in row["conflicts"])
    status="CONSISTENT_FOR_REVIEW" if not reasons else "DEFER"
    result={"schema_version":"opportunity-decision-bridge/0.1.0","as_of":cutoff,"status":status,
      "opportunity_id":selected if row else None,"scenario_id":scenario_id,"decision_id":decision.get("decision_id"),
      "opportunity_scenario_id":row.get("scenario_id") if row else None,"reasons":sorted(set(reasons)),
      "limitations":["Read-only consistency bridge; does not change shadow decision or risk admission.","Consistency is not risk approval or execution permission."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["bridge_hash"]=_hash(result);return result
