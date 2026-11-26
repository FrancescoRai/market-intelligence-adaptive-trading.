"""Integrated descriptive forecast, outcome and Decision Memory analytics."""
from __future__ import annotations

from collections import Counter, defaultdict
import json

from .forecast_ledger import list_forecasts, load_outcomes
from .decision_memory import list_decisions

_SUCCESS = {"CONFIRMED", "CONDITION_MET"}
_FAILURE = {"INVALIDATED", "CONDITION_NOT_MET"}
_UNRESOLVED = {"NO_OUTCOME", "MIXED", "INDETERMINATE", "EXPIRED"}


def _method_key(value):
    return json.dumps(value if isinstance(value, (dict, list)) else {},
                      sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def build_forecast_intelligence_report(forecast_root, decision_root=None, *, instrument=None):
    """Read-only joined view; exact forecast IDs are the sole decision-link key."""
    forecasts = list_forecasts(forecast_root)
    selected = [f for f in forecasts if instrument is None or f["instrument"].upper() == instrument.upper()]
    decision_store = decision_root if decision_root is not None else forecast_root
    decisions = list_decisions(decision_store, instrument=instrument, forecast_root=forecast_root)
    links = defaultdict(list)
    for decision in decisions:
        for ref in decision.get("forecast_refs", []):
            links[ref["forecast_id"]].append(decision)

    rows = []; counts = Counter(); by_method = defaultdict(Counter); unresolved = []
    classified = Counter()
    for forecast in selected:
        outcomes = load_outcomes(forecast_root, forecast["forecast_id"])
        outcomes.sort(key=lambda o: (o["evaluated_at"], o["outcome_id"]))
        latest = outcomes[-1] if outcomes else None
        status = latest["outcome_status"] if latest else "NO_OUTCOME"
        classification = ("DESCRIPTIVE_SUCCESS" if status in _SUCCESS else
                         "DESCRIPTIVE_FAILURE" if status in _FAILURE else "UNRESOLVED")
        counts[status] += 1; classified[classification] += 1
        method_key = _method_key(forecast.get("methodology_versions"))
        context_labels = forecast.get("context_labels", {})
        linked = links.get(forecast["forecast_id"], [])
        bucket = by_method[method_key]
        bucket["forecast_count"] += 1; bucket[status] += 1
        bucket["decision_linked"] += bool(linked)
        if classification == "UNRESOLVED":
            unresolved.append({"forecast_id": forecast["forecast_id"], "status": status,
                               "horizon_end_at": forecast["horizon_end_at"]})
        rows.append({"forecast_id": forecast["forecast_id"], "instrument": forecast["instrument"],
          "timeframe": forecast["timeframe"], "record_type": forecast["record_type"],
          "hypothesis": forecast.get("scenario", {}).get("hypothesis"),
          "methodology_versions": forecast.get("methodology_versions", {}),
          "context_labels": context_labels, "outcome_status": status,
          "classification": classification, "latest_outcome_id": latest.get("outcome_id") if latest else None,
          "decision_count": len(linked), "decision_ids": sorted(d["decision_id"] for d in linked),
          "decision_types": sorted({d["decision_type"] for d in linked})})

    method_rows = []
    for key, bucket in sorted(by_method.items()):
        status_inventory = {status: bucket[status] for status in sorted(bucket)
                           if status not in {"forecast_count", "decision_linked"}}
        resolved = bucket["CONFIRMED"] + bucket["CONDITION_MET"] + bucket["INVALIDATED"] + bucket["CONDITION_NOT_MET"]
        successes = bucket["CONFIRMED"] + bucket["CONDITION_MET"]
        method_rows.append({"methodology_versions": json.loads(key), "forecast_count": bucket["forecast_count"],
            "decision_linked_count": bucket["decision_linked"], "outcome_status_counts": status_inventory,
            "resolved_count": resolved, "unresolved_count": bucket["forecast_count"] - resolved,
            "success_share_of_resolved": successes / resolved if resolved else None})

    coverage = sum(bool(links.get(f["forecast_id"])) for f in selected)
    resolved = classified["DESCRIPTIVE_SUCCESS"] + classified["DESCRIPTIVE_FAILURE"]
    return {"schema_version": "forecast-intelligence-report/0.3.0",
      "filters": {"instrument": instrument}, "forecast_count": len(rows),
      "summary": {"resolved_count": resolved, "unresolved_count": classified["UNRESOLVED"],
                  "resolution_coverage": resolved / len(rows) if rows else None,
                  "success_count": classified["DESCRIPTIVE_SUCCESS"],
                  "failure_count": classified["DESCRIPTIVE_FAILURE"],
                  "success_share_of_resolved": classified["DESCRIPTIVE_SUCCESS"] / resolved if resolved else None},
      "outcome_status_counts": dict(sorted(counts.items())),
      "decision_linkage_coverage": {"linked_forecasts": coverage, "total_forecasts": len(rows),
                                    "rate": coverage / len(rows) if rows else None},
      "unresolved_count": len(unresolved), "unresolved": unresolved,
      "methodology_groups": method_rows, "records": rows, "decision_count": len(decisions),
      "limitations": ["Links exist only when Decision Memory forecast_refs explicitly references the forecast ID.",
       "Latest evaluated outcome is displayed; source records remain append-only.",
       "Outcome classification is based on frozen evaluation status, not profitability.",
       "Methodology grouping is descriptive metadata grouping, not causal attribution or quality ranking.",
       "NO_TRADE records are not treated as forecast successes or failures.",
       "This is descriptive and does not infer profitability, execution, or authorization."]}
