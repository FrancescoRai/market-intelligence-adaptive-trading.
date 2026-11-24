"""Deterministic outcome evaluation for frozen closed-bar threshold rules."""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

import pandas as pd

from .forecast_ledger import load_forecast, record_outcome


def _timestamp(value: str, field: str) -> pd.Timestamp:
    try:
        parsed = pd.Timestamp(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must be timezone-aware")
    return parsed.tz_convert("UTC")


def _matches(value: float, operator: str, threshold: float) -> bool:
    return {
        "gt": value > threshold,
        "gte": value >= threshold,
        "lt": value < threshold,
        "lte": value <= threshold,
        "eq": value == threshold,
    }[operator]


def build_outcome_record(forecast: dict, bars: pd.DataFrame, *, evaluated_at: str) -> dict:
    """Evaluate a frozen close-threshold rule using only bars closed by horizon_end."""
    if not isinstance(forecast, dict):
        raise ValueError("Forecast must be an object")
    evaluation = forecast.get("evaluation")
    if not isinstance(evaluation, dict) or evaluation.get("metric") != "closed_bar_threshold":
        raise ValueError("Forecast does not contain a supported closed_bar_threshold rule")
    cutoff = _timestamp(evaluated_at, "evaluated_at")
    horizon_start = _timestamp(forecast["horizon_start_at"], "horizon_start_at")
    horizon_end = _timestamp(forecast["horizon_end_at"], "horizon_end_at")
    if cutoff < horizon_end:
        raise ValueError("Outcome cannot be evaluated before the forecast horizon ends")
    if not isinstance(bars, pd.DataFrame):
        raise ValueError("Historical bars must be a DataFrame")
    required = {"time", "close"}
    if missing := sorted(required.difference(bars.columns)):
        raise ValueError(f"Historical bars missing columns: {', '.join(missing)}")

    data = bars.copy()
    if not data.empty:
        parsed_times = []
        for value in data["time"]:
            timestamp = pd.Timestamp(value)
            if timestamp.tzinfo is None:
                raise ValueError("Every bar timestamp must be timezone-aware")
            parsed_times.append(timestamp.tz_convert("UTC"))
        data["time"] = pd.to_datetime(parsed_times, utc=True)
        if data["time"].duplicated().any():
            raise ValueError("Historical bars contain duplicate timestamps")
        data["close"] = pd.to_numeric(data["close"], errors="coerce")
        if data["close"].isna().any() or not all(math.isfinite(float(value)) for value in data["close"]):
            raise ValueError("Historical close values must be finite numeric values")
        data = data.sort_values("time").reset_index(drop=True)
        data["available_at"] = data["time"].shift(-1)
        eligible = data.loc[
            data["available_at"].notna()
            & (data["available_at"] > horizon_start)
            & (data["available_at"] <= horizon_end)
            & (data["available_at"] <= cutoff)
        ]
    else:
        eligible = data

    evaluation_copy = dict(evaluation)
    if eligible.empty:
        observed_at = horizon_end
        outcome_status = "INDETERMINATE"
        result = {
            "evaluation": evaluation_copy,
            "metric": "closed_bar_threshold",
            "matched": None,
            "reason": "No closed bar for the configured timeframe was provably available by horizon_end.",
            "interpretation": (
                "Outcome is indeterminate because the local archive does not contain "
                "a qualifying closed bar; this is not evidence that the condition failed."
            ),
            "profitability_assessment": "NOT_EVALUATED",
        }
        evidence_refs = []
        observed_identity = "no-eligible-bar"
    else:
        row = eligible.iloc[-1]
        observed_value = float(row["close"])
        threshold = float(evaluation["threshold"])
        matched = _matches(observed_value, evaluation["operator"], threshold)
        available_at = row["available_at"].isoformat().replace("+00:00", "Z")
        bar_open_time = row["time"].isoformat().replace("+00:00", "Z")
        observed_at = row["available_at"]
        outcome_status = "CONDITION_MET" if matched else "CONDITION_NOT_MET"
        result = {
            "evaluation": evaluation_copy,
            "metric": "closed_bar_threshold",
            "timeframe": evaluation["timeframe"],
            "field": "close",
            "operator": evaluation["operator"],
            "threshold": threshold,
            "observed_value": observed_value,
            "matched": matched,
            "bar_open_time": bar_open_time,
            "bar_available_at": available_at,
            "interpretation": (
                "The predeclared threshold condition was met."
                if matched else "The predeclared threshold condition was not met."
            ),
            "profitability_assessment": "NOT_EVALUATED",
        }
        observed_identity = "|".join((
            forecast["forecast_id"], evaluation["timeframe"], bar_open_time,
            available_at, repr(observed_value),
        ))
        evidence_id = "ev_out_" + hashlib.sha256(observed_identity.encode("utf-8")).hexdigest()[:24]
        evidence_refs = [{"evidence_id": evidence_id, "available_at": available_at}]

    evaluated_iso = cutoff.isoformat().replace("+00:00", "Z")
    outcome_identity = "|".join((forecast["forecast_id"], evaluated_iso, observed_identity))
    outcome_id = "out_" + hashlib.sha256(outcome_identity.encode("utf-8")).hexdigest()[:32]
    return {
        "outcome_id": outcome_id,
        "forecast_id": forecast["forecast_id"],
        "outcome_status": outcome_status,
        "observed_at": observed_at.isoformat().replace("+00:00", "Z"),
        "evaluated_at": evaluated_iso,
        "result": result,
        "evidence_refs": evidence_refs,
    }


def evaluate_and_record_outcome(
    ledger_root: str | Path,
    forecast_id: str,
    bars: pd.DataFrame,
    *,
    evaluated_at: str,
) -> dict:
    """Load a frozen forecast, evaluate it, and append a separate immutable outcome."""
    forecast = load_forecast(ledger_root, forecast_id)
    outcome = build_outcome_record(forecast, bars, evaluated_at=evaluated_at)
    path = record_outcome(ledger_root, outcome)
    return {"outcome": outcome, "path": str(path)}
