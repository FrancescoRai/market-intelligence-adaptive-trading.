"""Outcome-derived forecast calibration analytics (descriptive, non-predictive)."""
from __future__ import annotations

from collections import defaultdict
import json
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
    """Group frozen forecast outcomes by methodology and explicit context labels."""
    if not isinstance(success_statuses, (tuple, list, set)) or not isinstance(failure_statuses, (tuple, list, set)):
        raise ValueError("status mappings must be sequences or sets")
    success, failure = set(success_statuses), set(failure_statuses)
    if not success or not failure:
        raise ValueError("status mappings cannot be empty")
    if any(not isinstance(x, str) or not x.strip() for x in success | failure):
        raise ValueError("status mapping values must be non-empty strings")
    if success & failure:
        raise ValueError("success and failure status sets must not overlap")

    forecasts = list_forecasts(root)
    selected = [f for f in forecasts if f["record_type"] == "FORECAST"
        and (not instrument or f["instrument"].upper() == instrument.upper())
        and (not model_version or f["model_version"] == model_version)
        and (not timeframe or f["timeframe"].upper() == timeframe.upper())]
    groups: dict[tuple, dict[str, Any]] = defaultdict(
        lambda: {"issued": 0, "scored": 0, "success": 0, "failure": 0,
                 "unscored": 0, "outcome_ids": []})
    total = {"issued": 0, "scored": 0, "success": 0, "failure": 0, "unscored": 0}

    for forecast in selected:
        mv = forecast.get("methodology_versions", {})
        methodology_key = ",".join(f"{k}={v}" for k, v in sorted(mv.items())) if isinstance(mv, dict) else "UNSPECIFIED"
        context = forecast.get("context_labels", {})
        context_key = json.dumps(context if isinstance(context, (dict, list)) else {},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        key = (forecast["instrument"].upper(), forecast["timeframe"].upper(),
            forecast["model_version"], forecast["scenario"]["hypothesis"].upper(),
            methodology_key, context_key)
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
        n = bucket["scored"]
        return {**bucket, "success_rate": bucket["success"] / n if n else None,
                "failure_rate": bucket["failure"] / n if n else None}

    result_groups = []
    for key in sorted(groups):
        result_groups.append({"instrument": key[0], "timeframe": key[1],
            "model_version": key[2], "hypothesis": key[3],
            "methodology_versions": key[4], "context_labels": json.loads(key[5]),
            **finalize(groups[key])})
    total["success_rate"] = total["success"] / total["scored"] if total["scored"] else None
    total["failure_rate"] = total["failure"] / total["scored"] if total["scored"] else None
    return {"schema_version": "forecast-calibration-summary/0.2.0",
        "filters": {"instrument": instrument, "model_version": model_version, "timeframe": timeframe},
        "overall": total, "groups": result_groups,
        "limitations": ["Descriptive outcome summary only; not a probability forecast or profitability measure.",
            "Only explicit success/failure status mappings are scored; unresolved outcomes are excluded.",
            "Latest evaluated outcome per forecast is used; original ledger records remain immutable.",
            "Context cohort labels are used only when explicitly captured; they are not reconstructed.",
            "Context-aware groups may have small sample sizes; no significance or causality is claimed.",
            "No execution or position sizing is performed."]}
