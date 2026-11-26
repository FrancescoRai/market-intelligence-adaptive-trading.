"""Fail-closed deterministic no-trade gate; assessment only, never execution."""
from __future__ import annotations

REQUIRED=("data_quality_accepted","risk_approved","scenario_valid","spread_within_limit","market_data_fresh","evidence_consistent")

def evaluate_no_trade_gate(*,data_quality_accepted:bool|None,risk_approved:bool|None,scenario_valid:bool|None,spread_within_limit:bool|None,market_data_fresh:bool|None,evidence_consistent:bool|None,additional_blockers:list[str]|None=None)->dict:
    """Return explicit blocking reasons; unknown/missing gate inputs fail closed."""
    values={"data_quality_accepted":data_quality_accepted,"risk_approved":risk_approved,"scenario_valid":scenario_valid,"spread_within_limit":spread_within_limit,"market_data_fresh":market_data_fresh,"evidence_consistent":evidence_consistent}
    blockers=[]
    for key,value in values.items():
        if value is not True: blockers.append(key+": "+("not confirmed" if value is None else "failed"))
    for reason in additional_blockers or []:
        if not isinstance(reason,str) or not reason.strip(): raise ValueError("additional blockers must be non-empty strings")
        blockers.append("additional: "+reason.strip())
    return {"schema_version":"no-trade-gate/0.1.0","decision":"NO_TRADE" if blockers else "ELIGIBLE_FOR_REVIEW","blockers":blockers,"gate_count":len(values),"passed_gate_count":sum(value is True for value in values.values()),"execution_authorized":False,"automated_execution_authorized":False,"limitations":["ELIGIBLE_FOR_REVIEW is not trade approval; it only means this gate has no detected blockers.","Execution is not authorized by this function."]}
