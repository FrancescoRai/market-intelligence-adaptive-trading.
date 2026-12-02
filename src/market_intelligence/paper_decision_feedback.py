"""Read-only, cutoff-bound linkage of paper fills to immutable decisions."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json

SCHEMA="paper-decision-feedback/0.1.0"


def _utc(value):
    if not isinstance(value,str):raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def _hash(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def _verified_hash(packet,field):
    if not isinstance(packet,dict) or not isinstance(packet.get(field),str):return False
    body={key:value for key,value in packet.items() if key!=field}
    try:return _hash(body)==packet[field]
    except (TypeError,ValueError):return False


def _decimal(value):
    if isinstance(value,bool) or value is None:return None
    try:number=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError):return None
    return number if number.is_finite() else None


def _summarize_by_instrument(linked,unlinked):
    instruments=sorted({str(row.get("instrument","")).upper() for row in linked+unlinked if row.get("instrument")})
    summaries=[]
    for instrument in instruments:
        rows=[row for row in linked if str(row.get("instrument","")).upper()==instrument]
        rejected=[row for row in unlinked if str(row.get("instrument","")).upper()==instrument]
        native={};currency={}
        for row in rows:
            unit=row.get("native_pnl_unit")
            pnl=_decimal(row.get("native_pnl"))
            if isinstance(unit,str) and unit and pnl is not None:
                native.setdefault(unit,[Decimal(0),0]);native[unit][0]+=pnl;native[unit][1]+=1
            account_currency=row.get("account_currency")
            account_pnl=_decimal(row.get("pnl_account_currency"))
            if row.get("monetary_valuation_status")=="AVAILABLE" and isinstance(account_currency,str) and account_currency and account_pnl is not None:
                currency.setdefault(account_currency.upper(),[Decimal(0),0]);currency[account_currency.upper()][0]+=account_pnl;currency[account_currency.upper()][1]+=1
        r_values=[_decimal(row.get("net_realized_r_multiple")) if row.get("monetary_valuation_status")=="AVAILABLE" and row.get("r_status")=="AVAILABLE" else None for row in rows]
        valid_r=[value for value in r_values if value is not None]
        r_complete=bool(rows) and len(valid_r)==len(rows)
        summaries.append({"instrument":instrument,"linked_trade_count":len(rows),"unlinked_trade_count":len(rejected),
            "native_pnl_groups":[{"unit":unit,"net_pnl":str(values[0]),"trade_count":values[1]} for unit,values in sorted(native.items())],
            "account_currency_groups":[{"currency":ccy,"net_pnl":str(values[0]),"trade_count":values[1]} for ccy,values in sorted(currency.items())],
            "r_summary":{"status":"AVAILABLE" if r_complete else "INCOMPLETE","trade_count":len(valid_r),
                "unvalued_trade_count":len(rows)-len(valid_r),"mean_r":str(sum(valid_r,Decimal(0))/len(valid_r)) if r_complete else None}})
    return summaries


def build_paper_decision_feedback(*,decisions,paper_performance,as_of,paper_valuation=None):
    cutoff=_utc(as_of)
    if not isinstance(decisions,list):raise ValueError("decisions must be a list")
    if not isinstance(paper_performance,dict):raise ValueError("paper performance must be an object")
    base={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"read_only":True,
        "learning_enabled":False,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    if paper_performance.get("status") in {"NOT_CONFIGURED","BLOCKED"}:
        result={**base,"status":"NOT_CONFIGURED" if paper_performance.get("status")=="NOT_CONFIGURED" else "BLOCKED",
            "reason":"PAPER_PERFORMANCE_UNAVAILABLE","linked_trades":[],"unlinked_trades":[]}
        result["feedback_hash"]=_hash(result);return result
    if not _verified_hash(paper_performance,"report_hash"):
        result={**base,"status":"BLOCKED","reason":"PAPER_PERFORMANCE_HASH_INVALID","linked_trades":[],"unlinked_trades":[]}
        result["feedback_hash"]=_hash(result);return result
    decision_map={};issues=[]
    seen_decisions=set();duplicate_decisions=set()
    for decision in decisions:
        if not isinstance(decision,dict) or not isinstance(decision.get("decision_id"),str):
            issues.append("DECISION_RECORD_INVALID");continue
        did=decision["decision_id"]
        if did in seen_decisions:
            issues.append("DECISION_ID_DUPLICATE");duplicate_decisions.add(did);decision_map.pop(did,None);continue
        seen_decisions.add(did)
        try:decision_at=_utc(decision.get("decision_at") or decision.get("as_of"))
        except (TypeError,ValueError):issues.append("DECISION_TIMESTAMP_INVALID");continue
        if decision_at<=cutoff:decision_map[did]=decision
    for did in duplicate_decisions:decision_map.pop(did,None)
    if not isinstance(paper_performance.get("closed_trades"),list):
        result={**base,"status":"BLOCKED","reason":"PAPER_PERFORMANCE_SCHEMA_INVALID","linked_trades":[],"unlinked_trades":[]}
        result["feedback_hash"]=_hash(result);return result
    valuation_by_intent={}
    duplicated_valuation_ids=set()
    valuation_valid=False
    if paper_valuation is not None:
        valuation_valid=_verified_hash(paper_valuation,"valuation_hash") and paper_valuation.get("source_report_hash")==paper_performance.get("report_hash")
        if valuation_valid:
            for row in paper_valuation.get("trade_results",[]):
                if isinstance(row,dict) and isinstance(row.get("intent_id"),str):
                    intent_id=row["intent_id"]
                    if intent_id in valuation_by_intent:duplicated_valuation_ids.add(intent_id)
                    else:valuation_by_intent[intent_id]=row
            for intent_id in duplicated_valuation_ids:valuation_by_intent.pop(intent_id,None)
            if duplicated_valuation_ids:issues.append("PAPER_VALUATION_INTENT_ID_DUPLICATE")
        else:issues.append("PAPER_VALUATION_HASH_OR_SOURCE_MISMATCH")
    linked=[];unlinked=[]
    trade_rows=paper_performance.get("closed_trades",[])
    trade_id_counts={}
    for row in trade_rows:
        if isinstance(row,dict) and isinstance(row.get("intent_id"),str):trade_id_counts[row["intent_id"]]=trade_id_counts.get(row["intent_id"],0)+1
    for trade in trade_rows:
        if not isinstance(trade,dict):issues.append("PAPER_TRADE_RECORD_INVALID");continue
        try:closed_at=_utc(trade.get("closed_at"))
        except (TypeError,ValueError):issues.append("PAPER_TRADE_TIMESTAMP_INVALID");continue
        if closed_at>cutoff:continue
        did=trade.get("decision_id");decision=decision_map.get(did)
        reason=None
        if trade_id_counts.get(trade.get("intent_id"),0)>1:reason="PAPER_INTENT_ID_DUPLICATE"
        elif not isinstance(did,str) or not did:reason="DECISION_ID_MISSING"
        elif decision is None:reason="DECISION_NOT_FOUND_OR_NOT_VISIBLE"
        elif str(decision.get("instrument","")).upper()!=str(trade.get("instrument","")).upper():reason="INSTRUMENT_MISMATCH"
        elif not isinstance(trade.get("scenario_id"),str) or not trade.get("scenario_id"):
            reason="SCENARIO_ID_MISSING"
        elif not isinstance(decision.get("scenario_refs"),list) or not any(isinstance(ref,dict) and ref.get("scenario_id")==trade.get("scenario_id") for ref in decision.get("scenario_refs",[])):
            reason="SCENARIO_NOT_LINKED_TO_DECISION"
        if reason:
            unlinked.append({"intent_id":trade.get("intent_id"),"decision_id":did,"scenario_id":trade.get("scenario_id"),"reason":reason})
            continue
        row={"intent_id":trade.get("intent_id"),"decision_id":did,"scenario_id":trade.get("scenario_id"),
            "instrument":trade.get("instrument"),"side":trade.get("side"),"closed_at":trade.get("closed_at"),
            "native_pnl":trade.get("net_realized_pnl_native"),"native_pnl_unit":trade.get("pnl_unit"),
            "lifecycle_status":trade.get("lifecycle_status"),"decision_type":decision.get("decision_type")}
        valuation=valuation_by_intent.get(trade.get("intent_id")) if valuation_valid else None
        if valuation is not None:
            row.update({"monetary_valuation_status":valuation.get("status"),
                "pnl_account_currency":valuation.get("net_realized_pnl_account_currency"),
                "account_currency":valuation.get("pnl_currency"),"r_status":valuation.get("r_status"),
                "net_realized_r_multiple":valuation.get("net_realized_r_multiple"),
                "valuation_reason_codes":valuation.get("reason_codes",[])})
        linked.append(row)
    result={**base,"status":"AVAILABLE_WITH_ISSUES" if issues or unlinked else "AVAILABLE",
        "source_report_hash":paper_performance.get("report_hash"),"valuation_linked":valuation_valid,
        "linked_trade_count":len(linked),"unlinked_trade_count":len(unlinked),
        "linked_trades":linked,"unlinked_trades":unlinked,"analytics_by_instrument":_summarize_by_instrument(linked,unlinked),"issues":sorted(set(issues)),
        "interpretation":"Descriptive paper outcome linkage; no feedback changes decisions, risk policy, methodology or learning.",
        "limitations":["Exact decision and scenario IDs are required; no timestamp-nearest matching is used.",
            "Native PnL is never treated as account-currency PnL.","Paper fills do not establish live execution or strategy edge."]}
    result["feedback_hash"]=_hash(result)
    return result
