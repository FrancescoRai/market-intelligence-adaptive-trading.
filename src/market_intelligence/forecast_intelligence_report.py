"""Integrated descriptive forecast, outcome and Decision Memory analytics."""
from __future__ import annotations
from collections import Counter, defaultdict
from .forecast_ledger import list_forecasts, load_outcomes
from .decision_memory import list_decisions


def _method_key(value):
    if isinstance(value,dict):
        return tuple(sorted((str(k),str(v)) for k,v in value.items()))
    return (("metadata","UNSPECIFIED"),)


def build_forecast_intelligence_report(forecast_root, decision_root=None, *, instrument=None):
    """Read-only joined view; exact forecast IDs are the sole decision-link key."""
    forecasts=list_forecasts(forecast_root)
    selected=[f for f in forecasts if instrument is None or f["instrument"].upper()==instrument.upper()]
    decision_store=decision_root if decision_root is not None else forecast_root
    decisions=list_decisions(decision_store,instrument=instrument,forecast_root=forecast_root)
    links=defaultdict(list)
    for d in decisions:
        for ref in d.get("forecast_refs",[]):
            links[ref["forecast_id"]].append(d)
    rows=[]; counts=Counter(); by_method=defaultdict(Counter); unresolved=[]
    for f in selected:
        outcomes=load_outcomes(forecast_root,f["forecast_id"])
        outcomes.sort(key=lambda o:(o["evaluated_at"],o["outcome_id"]))
        latest=outcomes[-1] if outcomes else None
        status=latest["outcome_status"] if latest else "NO_OUTCOME"
        counts[status]+=1
        method=_method_key(f.get("methodology_versions"))
        linked=links.get(f["forecast_id"],[])
        bucket=by_method[method]
        bucket["forecast_count"]+=1; bucket[status]+=1; bucket["decision_linked"]+=bool(linked)
        if status in {"NO_OUTCOME","MIXED","INDETERMINATE","EXPIRED"}:
            unresolved.append({"forecast_id":f["forecast_id"],"status":status,"horizon_end_at":f["horizon_end_at"]})
        rows.append({"forecast_id":f["forecast_id"],"instrument":f["instrument"],
          "timeframe":f["timeframe"],"record_type":f["record_type"],
          "hypothesis":f.get("scenario",{}).get("hypothesis"),
          "methodology_versions":f.get("methodology_versions",{}),
          "outcome_status":status,"latest_outcome_id":latest.get("outcome_id") if latest else None,
          "decision_count":len(linked),"decision_ids":sorted(d["decision_id"] for d in linked),
          "decision_types":sorted({d["decision_type"] for d in linked})})
    method_rows=[]
    for key,b in sorted(by_method.items()):
        method_rows.append({"methodology_versions":dict(key),"forecast_count":b["forecast_count"],
            "decision_linked_count":b["decision_linked"],"outcome_status_counts":{
            status:b[status] for status in sorted(b) if status not in {"forecast_count","decision_linked"}}})
    coverage=sum(bool(links.get(f["forecast_id"])) for f in selected)
    return {"schema_version":"forecast-intelligence-report/0.2.0",
      "filters":{"instrument":instrument},"forecast_count":len(rows),
      "outcome_status_counts":dict(sorted(counts.items())),"decision_linkage_coverage":{
      "linked_forecasts":coverage,"total_forecasts":len(rows),"rate":coverage/len(rows) if rows else None},
      "unresolved_count":len(unresolved),"unresolved":unresolved,
      "methodology_groups":method_rows,"records":rows,"decision_count":len(decisions),
      "limitations":["Links exist only when Decision Memory forecast_refs explicitly references the forecast ID.",
       "Latest evaluated outcome is displayed; source records remain append-only.",
       "Methodology grouping is metadata grouping, not causal attribution or quality ranking.",
       "This is descriptive and does not infer profitability, execution, or authorization."]}
