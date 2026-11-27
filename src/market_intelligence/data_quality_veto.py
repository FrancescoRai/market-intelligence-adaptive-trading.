"""A-324 fail-closed quality veto over integrated context and downstream packet."""
from __future__ import annotations


def evaluate_data_quality_veto(context:dict,*,required_timeframes:tuple[str,...]|None=None):
    blockers=[];warnings=[]
    if not isinstance(context,dict):
        return {"status":"BLOCKED","blockers":["CONTEXT_NOT_OBJECT"],"execution_authorized":False}
    quality=context.get("quality",{})
    continuity=context.get("continuity",{})
    timeframes=context.get("timeframes",{})
    if not isinstance(quality,dict):
        blockers.append("QUALITY_REPORT_NOT_OBJECT");quality={}
    if not isinstance(continuity,dict):
        blockers.append("CONTINUITY_REPORT_NOT_OBJECT");continuity={}
    if not isinstance(timeframes,dict) or not timeframes:
        blockers.append("TIMEFRAME_CONTEXT_EMPTY");timeframes={}
    expected=list(required_timeframes or sorted(timeframes))
    for tf in expected:
        if tf not in timeframes:
            blockers.append("TIMEFRAME_MISSING:"+tf)
        q=quality.get(tf)
        if not isinstance(q,dict) or q.get("accepted") is not True:
            blockers.append("QUALITY_NOT_ACCEPTED:"+tf)
        elif q.get("warnings"):
            warnings.append("OHLC_QUALITY_REQUIRES_REVIEW:"+tf)
        report=continuity.get(tf)
        if not isinstance(report,dict):
            blockers.append("CONTINUITY_REPORT_MISSING:"+tf)
        else:
            missing=report.get("missing_intervals")
            if isinstance(missing,bool) or not isinstance(missing,int) or missing<0:
                blockers.append("CONTINUITY_REPORT_INVALID:"+tf)
            elif missing>0 or report.get("warnings"):
                warnings.append("CONTINUITY_REQUIRES_REVIEW:"+tf)
        row=timeframes.get(tf,{})
        if not isinstance(row,dict):
            blockers.append("TIMEFRAME_ROW_INVALID:"+tf)
        else:
            if not row.get("latest_available_bar"):
                blockers.append("AVAILABLE_BAR_MISSING:"+tf)
            if not row.get("latest_available_at"):
                blockers.append("AVAILABLE_TIMESTAMP_MISSING:"+tf)
    if context.get("status")!="AVAILABLE":
        blockers.append("CONTEXT_NOT_AVAILABLE")
    if context.get("execution_authorized") is True:
        blockers.append("CONTEXT_EXECUTION_FLAG_UNSAFE")
    return {
        "schema_version":"data-quality-veto/0.2.0",
        "instrument":context.get("instrument"),
        "as_of":context.get("as_of"),
        "required_timeframes":expected,
        "status":"BLOCKED" if blockers else "PASS_WITH_WARNINGS" if warnings else "PASS",
        "blockers":sorted(set(blockers)),
        "warnings":sorted(set(warnings)),
        "execution_authorized":False,
        "order_submission_allowed":False,
        "limitations":[
            "This gate consumes upstream OHLC quality and continuity reports; it does not independently authenticate feed or broker state.",
            "Unclassified continuity gaps remain warnings and prevent candidate admission until session/calendar-aware review is available.",
            "Availability timestamps must come from the next observed bar or an equivalent source-availability contract.",
            "PASS does not certify predictive quality.",
        ],
    }
