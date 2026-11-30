"""A413: adapter assembling existing immutable decision/forecast/outcome ledgers.

Read-only integration helper. It consumes canonical ledgers and never writes or
promotes feedback into adaptive learning, risk controls, or execution.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from .decision_feedback_cycle import compile_decision_feedback_cycle

def _utc(value):
    dt=datetime.fromisoformat(str(value).replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def build_ledger_feedback_packet(*, decisions, instrument, as_of, ledger_root):
    cutoff=_utc(as_of)
    root=Path(ledger_root)
    try:
        from .forecast_ledger import list_forecasts, load_outcomes
        forecasts=list_forecasts(root)
    except (ImportError, OSError, ValueError, TypeError):
        return {"schema_version":"decision-ledger-feedback-packet/0.1.0","status":"LEDGER_READ_BLOCKED","reason":"FORECAST_LEDGER_READ_FAILED","as_of":cutoff.isoformat(),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,"learning_enabled":False}
    visible_forecasts=[]
    outcomes=[]
    issues=[]
    for f in forecasts:
        if not isinstance(f,dict) or str(f.get("instrument","")).upper()!=str(instrument).upper(): continue
        if f.get("record_type")!="FORECAST": continue
        try: issued=_utc(f.get("issued_at") or f.get("information_cutoff"))
        except (ValueError,TypeError): issues.append("FORECAST_TIMESTAMP_INVALID");continue
        if issued>cutoff: continue
        visible_forecasts.append(f)
        try: outcome_rows=load_outcomes(root,f.get("forecast_id"))
        except (TypeError,ValueError,OSError): issues.append("OUTCOME_LEDGER_READ_FAILED");continue
        if isinstance(outcome_rows,list):
            for o in outcome_rows:
                if isinstance(o,dict): outcomes.append(o)
    visible_decisions=[]
    for d in decisions if isinstance(decisions,list) else []:
        if not isinstance(d,dict) or str(d.get("instrument","")).upper()!=str(instrument).upper(): continue
        try: stamp=_utc(d.get("information_cutoff") or d.get("decision_at"))
        except (ValueError,TypeError): issues.append("DECISION_TIMESTAMP_INVALID");continue
        if stamp<=cutoff: visible_decisions.append(d)
    # Forecast records are supplied as canonical payloads; the helper performs
    # a second cutoff/linkage check and explicit forecast_refs matching.
    try:
        report=compile_decision_feedback_cycle(decisions=visible_decisions,forecasts=visible_forecasts,outcomes=outcomes,as_of=cutoff.isoformat())
    except (ValueError,TypeError,KeyError,OverflowError) as exc:
        return {"schema_version":"decision-ledger-feedback-packet/0.1.0","status":"COMPILATION_BLOCKED","reason":"FEEDBACK_COMPILATION_FAILED","error_type":type(exc).__name__,"as_of":cutoff.isoformat(),"instrument":str(instrument).upper(),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,"learning_enabled":False}
    report["issues"]=sorted(set(report.get("issues",[])+issues))
    report["schema_version"]="decision-ledger-feedback-packet/0.1.0"
    report["source"]="IMMUTABLE_FORECAST_LEDGER_AND_DECISION_MEMORY"
    report["instrument"]=str(instrument).upper()
    report["status"]="AVAILABLE_WITH_ISSUES" if report["issues"] else report["status"]
    report["execution_authorized"]=False
    report["order_submission_allowed"]=False
    report["live_trading_enabled"]=False
    report["learning_enabled"]=False
    return report
