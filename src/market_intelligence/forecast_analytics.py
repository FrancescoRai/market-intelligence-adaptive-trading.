"""Descriptive quality reporting for immutable forecast and no-trade records."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .forecast_ledger import list_forecasts, load_outcomes


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def _cutoff(value: str | None):
    if value is None:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _scenario_id(forecast: dict) -> str | None:
    if forecast.get("record_type") == "FORECAST":
        scenario = forecast.get("scenario")
        return scenario.get("scenario_id") if isinstance(scenario, dict) else None
    assumptions = forecast.get("assumptions")
    return assumptions.get("scenario_id") if isinstance(assumptions, dict) else None


def build_forecast_quality_report(ledger_root: str | Path, *, as_of: str | None = None) -> dict:
    """Summarize outcomes visible at cutoff; no profitability interpretation."""
    forecasts = list_forecasts(ledger_root)
    cutoff = _cutoff(as_of)
    groups: dict[tuple, dict] = {}
    latest_status_counts: dict[str, int] = {}
    total_outcome_records = 0
    stored_outcome_records = 0
    records_with_outcome = 0
    pending_records = 0
    indeterminate_records = 0
    record_type_counts: dict[str, int] = {}
    record_type_outcome_counts: dict[str, dict[str, int]] = {}

    if cutoff is not None:
        forecasts = [forecast for forecast in forecasts
            if _cutoff(forecast["issued_at"]) <= cutoff]

    for forecast in forecasts:
        record_type = forecast.get("record_type", "UNKNOWN")
        record_type_counts[record_type] = record_type_counts.get(record_type, 0) + 1
        type_statuses = record_type_outcome_counts.setdefault(record_type, {})
        outcomes = load_outcomes(ledger_root, forecast["forecast_id"])
        stored_outcome_records += len(outcomes)
        if cutoff is not None:
            outcomes = [item for item in outcomes
                if _cutoff(item["evaluated_at"]) <= cutoff]
        total_outcome_records += len(outcomes)
        ordered = sorted(outcomes, key=lambda item: (item["evaluated_at"], item["outcome_id"]))
        latest = ordered[-1] if ordered else None
        if latest is None:
            pending_records += 1
        else:
            records_with_outcome += 1
            status = latest["outcome_status"]
            latest_status_counts[status] = latest_status_counts.get(status, 0) + 1
            type_statuses[status] = type_statuses.get(status, 0) + 1
            if status == "INDETERMINATE":
                indeterminate_records += 1

        evaluation_hash = hashlib.sha256(_canonical(forecast["evaluation"])).hexdigest()
        group_key = (record_type, forecast["instrument"], forecast["timeframe"],
                     _scenario_id(forecast), evaluation_hash)
        group = groups.setdefault(group_key, {
            "record_type": record_type, "instrument": forecast["instrument"],
            "timeframe": forecast["timeframe"], "scenario_id": _scenario_id(forecast),
            "evaluation": forecast["evaluation"], "forecast_count": 0,
            "records_with_outcome": 0, "pending_records": 0,
            "outcome_history_records": 0, "latest_outcome_status_counts": {},
            "condition_sample_count": 0, "condition_met_count": 0,
            "condition_not_met_count": 0, "indeterminate_count": 0, "forecast_ids": [],
        })
        group["forecast_count"] += 1
        group["outcome_history_records"] += len(ordered)
        group["forecast_ids"].append(forecast["forecast_id"])
        if latest is None:
            group["pending_records"] += 1
            continue
        group["records_with_outcome"] += 1
        statuses = group["latest_outcome_status_counts"]
        statuses[latest["outcome_status"]] = statuses.get(latest["outcome_status"], 0) + 1
        if latest["outcome_status"] == "CONDITION_MET":
            group["condition_sample_count"] += 1
            group["condition_met_count"] += 1
        elif latest["outcome_status"] == "CONDITION_NOT_MET":
            group["condition_sample_count"] += 1
            group["condition_not_met_count"] += 1
        elif latest["outcome_status"] == "INDETERMINATE":
            group["indeterminate_count"] += 1

    rollups: dict[tuple[str, str], dict] = {}
    for group in groups.values():
        key = (group["instrument"], group["timeframe"])
        rollup = rollups.setdefault(key, {
            "instrument": key[0], "timeframe": key[1], "group_count": 0,
            "record_count": 0, "records_with_outcome": 0, "pending_records": 0,
            "condition_sample_count": 0, "condition_met_count": 0,
            "condition_not_met_count": 0, "indeterminate_count": 0,
            "latest_outcome_status_counts": {},
        })
        rollup["group_count"] += 1
        for field in ("forecast_count", "records_with_outcome", "pending_records",
                      "condition_sample_count", "condition_met_count",
                      "condition_not_met_count", "indeterminate_count"):
            target = "record_count" if field == "forecast_count" else field
            rollup[target] += group[field]
        for status, count in group["latest_outcome_status_counts"].items():
            statuses = rollup["latest_outcome_status_counts"]
            statuses[status] = statuses.get(status, 0) + count

    rendered_rollups = []
    for key in sorted(rollups):
        item = rollups[key]
        item["outcome_coverage_fraction"] = item["records_with_outcome"] / item["record_count"] if item["record_count"] else None
        item["observed_condition_match_fraction"] = item["condition_met_count"] / item["condition_sample_count"] if item["condition_sample_count"] else None
        item["latest_outcome_status_counts"] = dict(sorted(item["latest_outcome_status_counts"].items()))
        rendered_rollups.append(item)

    rendered_groups = []
    for key in sorted(groups, key=lambda k: (k[0], k[1], k[2], k[3] or "", k[4])):
        group = groups[key]
        n = group["condition_sample_count"]
        group["observed_condition_match_fraction"] = group["condition_met_count"] / n if n else None
        group["forecast_ids"] = sorted(group["forecast_ids"])
        group["latest_outcome_status_counts"] = dict(sorted(group["latest_outcome_status_counts"].items()))
        rendered_groups.append(group)

    report_body = {
        "schema_version": "forecast-quality-report/0.2.0",
        "as_of": cutoff.isoformat().replace("+00:00", "Z") if cutoff is not None else None,
        "forecast_record_count": len(forecasts),
        "record_type_counts": dict(sorted(record_type_counts.items())),
        "record_type_latest_outcome_counts": {kind: dict(sorted(statuses.items()))
            for kind, statuses in sorted(record_type_outcome_counts.items())},
        "outcome_coverage_fraction": records_with_outcome / len(forecasts) if forecasts else None,
        "records_with_outcome": records_with_outcome, "pending_records": pending_records,
        "outcome_history_record_count": total_outcome_records,
        "stored_outcome_history_record_count": stored_outcome_records,
        "latest_outcome_status_counts": dict(sorted(latest_status_counts.items())),
        "indeterminate_records": indeterminate_records,
        "instrument_timeframe_rollups": rendered_rollups, "groups": rendered_groups,
        "limitations": ["Observed condition match fractions are descriptive frequencies, not predictive probabilities.",
            "FORECAST and NO_TRADE groups are kept separate; NO_TRADE condition outcomes are not decision-quality labels.",
            "No trade entries, exits, P&L, costs, spread, slippage, drawdown or expectancy are calculated.",
            "Forecast records issued after the cutoff are excluded from the report; latest visible outcome contributes.",
            "Only latest outcome visible at cutoff contributes; all immutable outcome versions remain stored.",
            "Calibration, causal performance attribution and out-of-sample validation are not implemented."],
    }
    report_id = "fq_" + hashlib.sha256(_canonical(report_body)).hexdigest()[:32]
    return {"report_id": report_id, **report_body}
