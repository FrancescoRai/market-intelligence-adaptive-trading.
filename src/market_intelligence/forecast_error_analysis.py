"""Structured descriptive analysis of forecast outcomes and unresolved records."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json

from .forecast_ledger import list_forecasts, load_outcomes


def _time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _group_key(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def analyze_forecast_errors(root: str, *, instrument: str | None = None,
                            model_version: str | None = None) -> dict:
    """Status inventory plus descriptive cohorts using only explicit record metadata."""
    forecasts = list_forecasts(root)
    selected = [f for f in forecasts if f["record_type"] == "FORECAST"
                and (instrument is None or f["instrument"].upper() == instrument.upper())
                and (model_version is None or f["model_version"] == model_version)]
    status_counts = Counter(); unresolved = []; rows = []; cohorts = Counter()
    for forecast in selected:
        outcomes = load_outcomes(root, forecast["forecast_id"])
        outcomes.sort(key=lambda x: (_time(x["evaluated_at"]), x["outcome_id"]))
        latest = outcomes[-1] if outcomes else None
        status = latest["outcome_status"] if latest else "NO_OUTCOME"
        status_counts[status] += 1
        if status in {"MIXED", "INDETERMINATE", "EXPIRED", "NO_OUTCOME"}:
            unresolved.append({"forecast_id": forecast["forecast_id"], "status": status,
                              "horizon_end_at": forecast["horizon_end_at"]})
        methodology = forecast.get("methodology_versions", {})
        # Context labels are accepted only when explicitly recorded, not inferred retrospectively.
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
                     "status": status, "issued_at": forecast["issued_at"],
                     "horizon_end_at": forecast["horizon_end_at"],
                     "outcome_id": latest.get("outcome_id") if latest else None})
    cohort_rows=[]
    for composite, count in sorted(cohorts.items()):
        dimensions_text, status = composite.rsplit("|", 1)
        cohort_rows.append({"dimensions": json.loads(dimensions_text), "status": status, "count": count})
    return {"schema_version": "forecast-error-analysis/0.2.0",
            "filters": {"instrument": instrument, "model_version": model_version},
            "forecast_count": len(selected), "status_counts": dict(sorted(status_counts.items())),
            "unresolved_count": len(unresolved), "unresolved": unresolved, "records": rows,
            "descriptive_cohorts": cohort_rows,
            "limitations": ["Descriptive cohorts are not causal error attribution.",
                            "Latest evaluated outcome is shown; all immutable outcome records remain available.",
                            "Unresolved classifications are not counted as successes or failures.",
                            "Regime/session context is included only if explicitly captured at forecast time.",
                            "No trading authorization or execution is performed."]}
