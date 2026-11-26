"""Structured descriptive analysis of forecast outcomes and unresolved records."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any

from .forecast_ledger import list_forecasts, load_outcomes


def _time(value: str) -> datetime:
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def analyze_forecast_errors(root: str, *, instrument: str | None = None,
                            model_version: str | None = None) -> dict:
    """Return a status and horizon audit, without inventing error causes.

    A forecast with no outcome or only ambiguous outcomes is unresolved.
    This module does not infer methodology blame or causal explanations.
    """
    forecasts=list_forecasts(root)
    selected=[f for f in forecasts if f["record_type"]=="FORECAST"
              and (instrument is None or f["instrument"].upper()==instrument.upper())
              and (model_version is None or f["model_version"]==model_version)]
    status_counts=Counter()
    unresolved=[]
    rows=[]
    for forecast in selected:
        outcomes=load_outcomes(root,forecast["forecast_id"])
        outcomes.sort(key=lambda x:(_time(x["evaluated_at"]),x["outcome_id"]))
        latest=outcomes[-1] if outcomes else None
        status=latest["outcome_status"] if latest else "NO_OUTCOME"
        status_counts[status]+=1
        if status in {"MIXED","INDETERMINATE","EXPIRED","NO_OUTCOME"}:
            unresolved.append({"forecast_id":forecast["forecast_id"],"status":status,
                              "horizon_end_at":forecast["horizon_end_at"]})
        methodology=forecast.get("methodology_versions",{})
        rows.append({"forecast_id":forecast["forecast_id"],"instrument":forecast["instrument"],
                     "timeframe":forecast["timeframe"],"model_version":forecast["model_version"],
                     "hypothesis":forecast["scenario"]["hypothesis"],
                     "methodology_versions":methodology,"status":status,
                     "issued_at":forecast["issued_at"],"horizon_end_at":forecast["horizon_end_at"],
                     "outcome_id":latest.get("outcome_id") if latest else None})
    return {"schema_version":"forecast-error-analysis/0.1.0",
            "filters":{"instrument":instrument,"model_version":model_version},
            "forecast_count":len(selected),"status_counts":dict(sorted(status_counts.items())),
            "unresolved_count":len(unresolved),"unresolved":unresolved,"records":rows,
            "limitations":["This is a structured audit, not causal error attribution.",
                          "Latest evaluated outcome is shown; all immutable outcome records remain available.",
                          "Unresolved classifications are not counted as successes or failures.",
                          "No trading authorization or execution is performed."]}
