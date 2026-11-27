"""Transparent descriptive aggregation of explicitly persisted forecast outcomes.

No candidate outcomes are accepted here: this reads the immutable ledger only.
Condition hit-rate is not trading PnL, nor a predictive skill score.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .forecast_ledger import list_forecasts, load_outcomes
from .settings import settings


def _key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _group_key(forecast: dict, outcome: dict, dimensions: tuple[str, ...]) -> dict:
    result = {}
    for dimension in dimensions:
        if dimension == "timeframe":
            result[dimension] = forecast.get("timeframe")
        elif dimension == "evaluation_timeframe":
            result[dimension] = forecast.get("evaluation", {}).get("timeframe")
        elif dimension == "model_version":
            result[dimension] = forecast.get("model_version")
        elif dimension == "methodology_versions":
            result[dimension] = forecast.get("methodology_versions")
        elif dimension == "outcome_status":
            result[dimension] = outcome.get("outcome_status")
        elif dimension == "operator":
            result[dimension] = forecast.get("evaluation", {}).get("operator")
        elif dimension == "evaluation_metric":
            result[dimension] = forecast.get("evaluation", {}).get("metric")
        else:
            raise ValueError(f"Unsupported aggregation dimension: {dimension}")
    return result


def _aggregate(records: list[dict]) -> dict:
    count = len(records)
    met = sum(1 for item in records if item["outcome"].get("result", {}).get("threshold_condition_met") is True)
    not_met = sum(1 for item in records if item["outcome"].get("result", {}).get("threshold_condition_met") is False)
    unclassified = count - met - not_met
    forecast_ids = {item["forecast"].get("forecast_id") for item in records if isinstance(item.get("forecast"), dict)}
    return {
        "records": count,
        "unique_forecasts": len(forecast_ids) if records and any("forecast" in item for item in records) else None,
        "condition_met": met,
        "condition_not_met": not_met,
        "unclassified": unclassified,
        "condition_met_rate": (met / (met + not_met)) if (met + not_met) else None,
        "rate_denominator": met + not_met,
        "interpretation": "descriptive_threshold_condition_rate_not_pnl_or_calibrated_skill",
    }


def review_persisted_forecast_outcomes(
    *, symbol: str | None = None, ledger_root: str | Path | None = None,
    dimensions: tuple[str, ...] = ("timeframe", "model_version"),
) -> dict:
    """Aggregate only immutable outcomes already persisted in the forecast ledger."""
    root = Path(ledger_root) if ledger_root is not None else settings.data_dir / "forecast_ledger"
    forecasts = list_forecasts(root)
    all_records = []
    unresolved = []
    for forecast in forecasts:
        if forecast.get("record_type") != "FORECAST":
            continue
        instrument = forecast.get("instrument", "")
        if symbol is not None and instrument.upper() != symbol.upper():
            continue
        outcomes = load_outcomes(root, forecast["forecast_id"])
        if not outcomes:
            unresolved.append({"forecast_id": forecast["forecast_id"], "instrument": instrument,
                              "status": "NO_PERSISTED_OUTCOME"})
        for outcome in outcomes:
            all_records.append({"forecast": forecast, "outcome": outcome})

    grouped: dict[str, list[dict]] = {}
    for record in all_records:
        group = _group_key(record["forecast"], record["outcome"], dimensions)
        grouped.setdefault(_key(group), []).append(record)

    groups = []
    for serialized, records in sorted(grouped.items()):
        groups.append({"dimensions": json.loads(serialized), **_aggregate(records)})

    instruments = sorted({item["forecast"].get("instrument") for item in all_records})
    report = {
        "schema_version": "persisted-forecast-outcome-review/0.1.0",
        "symbol_filter": symbol,
        "instruments_with_outcomes": instruments,
        "dimensions": list(dimensions),
        "overall": _aggregate(all_records),
        "groups": groups,
        "unresolved_forecasts": unresolved,
        "outcome_record_count": len(all_records),
        "unique_forecasts_with_outcomes": len({item["forecast"].get("forecast_id") for item in all_records}),
        "outcome_status_counts": {status: sum(1 for item in all_records if (item["outcome"].get("outcome_status") or "UNSPECIFIED")==status) for status in sorted({item["outcome"].get("outcome_status") or "UNSPECIFIED" for item in all_records})},
        "forecast_count_without_outcome": len(unresolved),
        "status": "DESCRIPTIVE_REVIEW",
        "limitations": [
            "Only explicitly persisted outcomes are included; candidate evaluations are excluded.",
            "Threshold condition rate is not a return, expectancy, risk-adjusted performance, or calibration metric.",
            "Multiple outcomes linked to one forecast are counted as separate outcome records.",
            "No statistical significance, sample-size adequacy, or causal attribution is inferred.",
        ],
        "execution_authorized": False,
    }
    report["report_hash"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return report
