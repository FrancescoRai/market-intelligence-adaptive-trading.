"""Structured descriptive analysis of forecast outcomes and unresolved records."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json

from .forecast_ledger import list_forecasts, load_outcomes

_SUCCESS = {"CONFIRMED", "CONDITION_MET"}
_FAILURE = {"INVALIDATED", "CONDITION_NOT_MET"}
_UNRESOLVED = {"MIXED", "INDETERMINATE", "EXPIRED", "NO_OUTCOME"}


def _time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _group_key(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def analyze_forecast_errors(root: str, *, instrument: str | None = None,
                            model_version: str | None = None) -> dict:
    """Descriptive inventory and cohorts; labels are not causal or profitability claims."""
    forecasts = list_forecasts(root)
    selected = [f for f in forecasts if f["record_type"] == "FORECAST"
                and (instrument is None or f["instrument"].upper() == instrument.upper())
                and (model_version is None or f["model_version"] == model_version)]
    status_counts = Counter(); unresolved = []; rows = []; cohorts = Counter()
    classifications = Counter()
    for forecast in selected:
        outcomes = load_outcomes(root, forecast["forecast_id"])
        outcomes.sort(key=lambda x: (_time(x["evaluated_at"]), x["outcome_id"]))
        latest = outcomes[-1] if outcomes else None
        status = latest["outcome_status"] if latest else "NO_OUTCOME"
        status_counts[status] += 1
        classification = ("DESCRIPTIVE_SUCCESS" if status in _SUCCESS else
                          "DESCRIPTIVE_FAILURE" if status in _FAILURE else "UNRESOLVED")
        classifications[classification] += 1
        if status in _UNRESOLVED:
            unresolved.append({"forecast_id": forecast["forecast_id"], "status": status,
                              "horizon_end_at": forecast["horizon_end_at"]})
        methodology = forecast.get("methodology_versions", {})
        context_labels = forecast.get("context_labels", {})
        if not isinstance(context_labels, (dict, list)):
            context_labels = {"invalid_context_labels": True}
        dimensions = {"instrument": forecast["instrument"], "timeframe": forecast["timeframe"],
                     "model_version": forecast["model_version"],
                     "methodology_versions": methodology, "context_labels": context_labels}
        cohorts[_group_key(dimensions) + "|" + status] += 1
        rows.append({"forecast_id": forecast["forecast_id"], "instrument": forecast["instrument"],
                     "timeframe": forecast["timeframe"], "model_version": forecast["model_version"],
                     "hypothesis": forecast["scenario"]["hypothesis"],
                     "methodology_versions": methodology, "context_labels": context_labels,
                     "status": status, "classification": classification, "issued_at": forecast["issued_at"],
                     "horizon_end_at": forecast["horizon_end_at"],
                     "outcome_id": latest.get("outcome_id") if latest else None})
    cohort_rows=[]
    for composite, count in sorted(cohorts.items()):
        dimensions_text, status = composite.rsplit("|", 1)
        classification = ("DESCRIPTIVE_SUCCESS" if status in _SUCCESS else
                          "DESCRIPTIVE_FAILURE" if status in _FAILURE else "UNRESOLVED")
        cohort_rows.append({"dimensions": json.loads(dimensions_text), "status": status,
                            "classification": classification, "count": count})
    resolved = classifications["DESCRIPTIVE_SUCCESS"] + classifications["DESCRIPTIVE_FAILURE"]
    summary = {"forecast_count": len(selected), "resolved_count": resolved,
               "unresolved_count": classifications["UNRESOLVED"],
               "resolution_coverage": resolved / len(selected) if selected else None,
               "success_count": classifications["DESCRIPTIVE_SUCCESS"],
               "failure_count": classifications["DESCRIPTIVE_FAILURE"],
               "success_share_of_resolved": (classifications["DESCRIPTIVE_SUCCESS"] / resolved
                                             if resolved else None)}
    return {"schema_version": "forecast-error-analysis/0.3.0",
            "filters": {"instrument": instrument, "model_version": model_version},
            "summary": summary, "forecast_count": len(selected),
            "status_counts": dict(sorted(status_counts.items())),
            "unresolved_count": len(unresolved), "unresolved": unresolved, "records": rows,
            "descriptive_cohorts": cohort_rows,
            "limitations": ["Success/failure labels are defined by the frozen forecast evaluation status, not profitability.",
                            "Success share uses resolved records only; unresolved records are excluded and coverage is reported.",
                            "Descriptive cohorts are not causal error attribution and are not statistically significance-tested.",
                            "Latest evaluated outcome is shown; all immutable outcome records remain available.",
                            "Regime/session context is included only if explicitly captured at forecast time.",
                            "NO_TRADE records are excluded from this forecast outcome analysis.",
                            "No trading authorization or execution is performed."]}
