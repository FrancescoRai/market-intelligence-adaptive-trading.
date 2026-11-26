"""Integrated forecast/decision-memory view; read-only and exact-link based."""
from __future__ import annotations
from collections import Counter
from .forecast_ledger import list_forecasts, load_outcomes
from .decision_memory import list_decisions


def build_forecast_intelligence_report(forecast_root, decision_root=None, *, instrument=None):
    """Combine immutable forecast outcome inventory with explicit Decision Memory links."""
    forecasts=list_forecasts(forecast_root)
    selected=[f for f in forecasts if instrument is None or f["instrument"].upper()==instrument.upper()]
    decisions=list_decisions(decision_root if decision_root is not None else forecast_root,
                             instrument=instrument,forecast_root=forecast_root)
    links={}
    for decision in decisions:
        for ref in decision.get("forecast_refs",[]):
            links.setdefault(ref["forecast_id"],[]).append(decision)
    rows=[]; counts=Counter()
    for f in selected:
        outcomes=load_outcomes(forecast_root,f["forecast_id"])
        outcomes.sort(key=lambda o:(o["evaluated_at"],o["outcome_id"]))
        latest=outcomes[-1] if outcomes else None
        status=latest["outcome_status"] if latest else "NO_OUTCOME"
        counts[status]+=1
        linked=links.get(f["forecast_id"],[])
        rows.append({"forecast_id":f["forecast_id"],"instrument":f["instrument"],
          "timeframe":f["timeframe"],"record_type":f["record_type"],
          "hypothesis":f.get("scenario",{}).get("hypothesis"),
          "methodology_versions":f.get("methodology_versions",{}),
          "outcome_status":status,"latest_outcome_id":latest.get("outcome_id") if latest else None,
          "decision_count":len(linked),"decision_ids":sorted(d["decision_id"] for d in linked),
          "decision_types":sorted({d["decision_type"] for d in linked})})
    return {"schema_version":"forecast-intelligence-report/0.1.0",
      "filters":{"instrument":instrument},"forecast_count":len(rows),
      "outcome_status_counts":dict(sorted(counts.items())),"records":rows,
      "decision_count":len(decisions),
      "limitations":["Links exist only when a Decision Memory forecast_refs entry explicitly references the forecast ID.",
       "Latest evaluated outcome is displayed; source records remain append-only.",
       "This report is descriptive and does not infer causality, profitability, execution, or authorization."]}
