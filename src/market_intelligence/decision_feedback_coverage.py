"""A414: descriptive coverage/maturity metrics for the canonical feedback packet."""
from __future__ import annotations
from collections import defaultdict
import hashlib,json

def summarize_feedback_coverage(packet):
    if not isinstance(packet,dict):
        return {"schema_version":"feedback-coverage/0.1.0","status":"BLOCKED","reason":"PACKET_NOT_OBJECT","execution_authorized":False}
    decisions=packet.get("decisions",[])
    if not isinstance(decisions,list): decisions=[]
    decision_count=len(decisions)
    links=[]; seen_f=set(); seen_o=set()
    cohorts=defaultdict(lambda:{"decision_count":0,"forecast_refs":0,"forecast_visible":0,"outcomes":0,"pending":0,"blocked":0})
    for d in decisions:
        if not isinstance(d,dict): continue
        key=(str(d.get("decision_type") or "UNKNOWN"),str(d.get("instrument") or packet.get("instrument") or "UNKNOWN"))
        cohorts[key]["decision_count"]+=1
        refs=d.get("forecast_links",[])
        if not isinstance(refs,list): continue
        for link in refs:
            if not isinstance(link,dict): continue
            cohorts[key]["forecast_refs"]+=1
            status=str(link.get("status") or "UNKNOWN")
            if status in {"FORECAST_MISSING_OR_NOT_VISIBLE","CAUSAL_LINK_BLOCKED"}:
                cohorts[key]["blocked"]+=1
                continue
            fid=link.get("forecast_id")
            if isinstance(fid,str) and fid:
                seen_f.add(fid); cohorts[key]["forecast_visible"]+=1
            outcomes=link.get("outcomes",[])
            if not isinstance(outcomes,list): outcomes=[]
            if outcomes:
                cohorts[key]["outcomes"]+=len(outcomes)
                for o in outcomes:
                    if isinstance(o,dict) and isinstance(o.get("outcome_id"),str): seen_o.add(o["outcome_id"])
            else:
                cohorts[key]["pending"]+=1
            links.append({"decision_id":d.get("decision_id"),"forecast_id":fid,"status":status,"outcome_count":len(outcomes)})
    total_refs=sum(x["forecast_refs"] for x in cohorts.values())
    total_linked=sum(x["forecast_visible"] for x in cohorts.values())
    total_outcomes=sum(x["outcomes"] for x in cohorts.values())
    rows=[{"decision_type":k[0],"instrument":k[1],**v} for k,v in sorted(cohorts.items())]
    payload={"schema_version":"feedback-coverage/0.1.0","status":"AVAILABLE" if packet.get("status") not in {"BLOCKED","LEDGER_READ_BLOCKED"} else "BLOCKED","as_of":packet.get("as_of"),"instrument":packet.get("instrument"),"decision_count":decision_count,"decision_forecast_reference_count":total_refs,"visible_linked_forecast_count":total_linked,"unique_visible_forecast_count":len(seen_f),"outcome_reference_count":total_outcomes,"unique_outcome_count":len(seen_o),"pending_reference_count":sum(x["pending"] for x in cohorts.values()),"blocked_reference_count":sum(x["blocked"] for x in cohorts.values()),"link_coverage_ratio":total_linked/total_refs if total_refs else None,"cohorts":rows,"interpretation":"Coverage and maturity descriptors only; not forecast accuracy, probability calibration, expectancy, or P&L.","research_only":True,"learning_enabled":False,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["content_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
