"""Versioned, deterministic Market State snapshot assembly."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

import pandas as pd

MARKET_STATE_SCHEMA_VERSION = "0.1.0"
ANALYSIS_VERSION = "mie-0.1.0"


def build_market_state(
    bars: pd.DataFrame,
    features: pd.DataFrame,
    swings: pd.DataFrame,
    structure_events: pd.DataFrame,
    liquidity_levels: pd.DataFrame,
    *,
    instrument: str,
    broker: str | None = None,
    as_of: str | None = None,\n    data_quality: str = "NOT_ASSESSED",
    missing_information: list[str] | None = None,
) -> dict:
    if bars.empty:
        raise ValueError("Cannot build Market State without bars")
    required = {"time", "open", "high", "low", "close"}
    if missing := sorted(required.difference(bars.columns)):
        raise ValueError(f"Missing Market State bar columns: {', '.join(missing)}")

    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True)
    data = data.sort_values("time").reset_index(drop=True)
    latest = data.iloc[-1]
    if as_of:\n        clock = pd.Timestamp(as_of)\n        clock = clock.tz_localize("UTC") if clock.tzinfo is None else clock.tz_convert("UTC")\n        as_of = clock.isoformat()\n    else:\n        as_of = latest["time"].isoformat()

    def records(frame: pd.DataFrame, time_column: str, limit: int = 20) -> list[dict]:
        if frame.empty or time_column not in frame.columns:
            return []
        selected = frame.copy()
        selected[time_column] = pd.to_datetime(selected[time_column], utc=True, errors="coerce")
        selected = selected.loc[selected[time_column] <= pd.Timestamp(as_of)]
        selected = selected.sort_values(time_column).tail(limit)
        clean = selected.astype(object).where(pd.notna(selected), None)
        return json.loads(clean.to_json(orient="records", date_format="iso"))

    available_levels = liquidity_levels.copy()
    if not available_levels.empty:
        available_levels["available_at"] = pd.to_datetime(
            available_levels["available_at"], utc=True, errors="coerce"
        )
        available_levels = available_levels.loc[
            available_levels["available_at"] <= pd.Timestamp(as_of)
        ]

    latest_features = {}
    if not features.empty:
        row = features.iloc[-1]
        for key in ("true_range", "candle_range", "body_size"):
            if key in features.columns and pd.notna(row[key]):
                latest_features[key] = float(row[key])
        for key in features.columns:
            if key.startswith(("atr_", "realized_volatility_")) and pd.notna(row[key]):
                latest_features[key] = float(row[key])

    return {
        "schema_version": MARKET_STATE_SCHEMA_VERSION,
        "analysis_version": ANALYSIS_VERSION,
        "instrument": instrument,
        "broker": broker,
        "as_of": as_of,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_quality": data_quality,
        "market_state": {
            "regime": "UNKNOWN",
            "direction": "UNKNOWN",
            "volatility_state": "UNKNOWN",
            "session": "UNKNOWN",
        },
        "observations": {
            "latest_ohlc": {
                "time": as_of, "open": float(latest["open"]), "high": float(latest["high"]),
                "low": float(latest["low"]), "close": float(latest["close"]),
            },
            "quantitative_features": latest_features,
        },
        "structural_events": records(structure_events, "event_time"),
        "swing_points": records(swings, "confirmed_at"),
        "liquidity_levels": records(available_levels, "available_at"),
        "interpretations": [],
        "scenarios": [],
        "uncertainties": ["Regime, direction and session classification are not implemented yet."],
        "missing_information": missing_information or [],
    }


def write_market_state(snapshot: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    temporary.replace(path)
