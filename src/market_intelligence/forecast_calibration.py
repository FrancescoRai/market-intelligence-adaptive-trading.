"""Outcome-derived forecast calibration analytics (descriptive, non-predictive).

Only outcome statuses explicitly mapped by the caller are scored. Ambiguous
outcomes are excluded from hit-rate denominators; no trading performance is
implied by this module.
"""
from __future__ import annotations

from collections import defaultdict\nimport json
from datetime import datetime, timezone
from typing import Any

from .forecast_ledger import list_forecasts, load_outcomes


def _utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def summarize_forecast_calibration(
    root: str,
    *,
    success_statuses: tuple[str, ...] = ("CONFIRMED", "CONDITION_MET"),
    failure_statuses: tuple[str, ...] = ("INVALIDATED", "CONDITION_NOT_MET"),
    instrument: str | None = None,
    model_version: str | None = None,
    timeframe: str | None = None,
) -> dict:
    """Produce grouped scorecards from immutable forecasts and separate outcomes.

    EXPired/MIXED/INDETERMINATE outcomes are not silently scored. If a forecast
    has multiple outcomes, the latest evaluated outcome is used for the current
    descriptive scorecard, while the ledger itself remains unchanged.
    """
    if not isinstance(success_statuses, (tuple, list, set)) or not isinstance(failure_statuses, (tuple, list, set)):
        raise ValueError("status mappings must be sequences or sets")
    success = set(success_statuses)
    failure = set(failure_statuses)
    if not success or not failure:
        raise ValueError("status mappings cannot be empty")
    if any(not isinstance(x, str) or not x.strip() for x in success | failure):
        raise ValueError("status mapping values must be non-empty strings")
    if success & failure:
        raise ValueError("success and failure status sets must not overlap")
    forecasts = list_forecasts(root)
    groups: dict[tuple[str, str, str, str, str], dict[str, Any]] = defaultdict(
        lambda: {"issued": 0, "scored": 0, "success": 0, "failure": 0, "unscored": 0, "outcome_ids": []}
    )
    total = {"issued": 0, "scored": 0, "success": 0, "failure": 0, "unscored": 0}
    selected = []
    for forecast in forecasts:
        if forecast["record_type"] != "FORECAST":
            continue
        if instrument and forecast["instrument"].upper() != instrument.upper():
            continue
        if model_version and forecast["model_version"] != model_version:
            continue
        if timeframe and forecast["timeframe"].upper() != timeframe.upper():
            continue
        selected.append(forecast)
    for forecast in selected:
        methodology_versions = forecast.get("methodology_versions", {})
        methodology_key = ",".join(f"{k}={v}" for k, v in sorted(methodology_versions.items())) if isinstance(methodology_versions, dict) else "UNSPECIFIED"
        key = (forecast["instrument"].upper(), forecast["timeframe"].upper(),
               forecast["model_version"], forecast["scenario"]["hypothesis"].upper(), methodology_key)
        group = groups[key]
        group["issued"] += 1
        total["issued"] += 1
        outcomes = load_outcomes(root, forecast["forecast_id"])
        outcomes.sort(key=lambda x: (_utc(x["evaluated_at"]), x["outcome_id"]))
        outcome = outcomes[-1] if outcomes else None
        if outcome is None or outcome["outcome_status"] not in success | failure:
            group["unscored"] += 1
            total["unscored"] += 1
            continue
        status = outcome["outcome_status"]
        group["scored"] += 1
        total["scored"] += 1
        group["outcome_ids"].append(outcome["outcome_id"])
        if status in success:
            group["success"] += 1
            total["success"] += 1
        else:
            group["failure"] += 1
            total["failure"] += 1
    def finalize(bucket):
        n=bucket["scored"]
        return {**bucket, "success_rate": bucket["success"]/n if n else None,
                "failure_rate": bucket["failure"]/n if n else None}
    result_groups=[]
    for key in sorted(groups):
        result_groups.append({"instrument":key[0],"timeframe":key[1],"model_version":key[2],
                              "hypothesis":key[3],"methodology_versions":key[4],\n                              "context_labels":json.loads(key[5]),**finalize(groups[key])})
    total["success_rate"]=total["success"]/total["scored"] if total["scored"] else None
    total["failure_rate"]=total["failure"]/total["scored"] if total["scored"] else None
    return {"schema_version":"forecast-calibration-summary/0.2.0",
            "filters":{"instrument":instrument,"model_version":model_version,"timeframe":timeframe},
            "overall":total,"groups":result_groups,
            "limitations":["Descriptive outcome summary only; not a probability forecast or profitability measure.",
                          "Only explicit success/failure status mappings are scored; mixed, indeterminate, expired and missing outcomes are excluded.",
                          "Latest evaluated outcome per forecast is used; original forecast and outcome ledger records are immutable.",\n                          "Context cohort labels are used only when explicitly captured; they are not reconstructed.",\n                          "Context-aware groups may have small sample sizes; no significance or causality is claimed.",
                          "No execution or position sizing is performed."]}
