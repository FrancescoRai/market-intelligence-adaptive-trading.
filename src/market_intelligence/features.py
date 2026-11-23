"""Deterministic, point-in-time market features for the first MIE slice.

Swing events are timestamped both at the pivot candle and at the later candle
that confirms them. Consumers must use confirmed_at for causal replay.
"""
from __future__ import annotations

import pandas as pd


def compute_quantitative_features(
    frame: pd.DataFrame,
    *,
    swing_left: int = 2,
    swing_right: int = 2,
    atr_period: int = 14,
    volatility_period: int = 20,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return per-bar features and confirmed swing events.

    Parameters are explicit and versionable. Defaults are engineering defaults,
    not calibrated trading thresholds or recommendations.
    """
    required = {"time", "open", "high", "low", "close"}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Missing feature input columns: {', '.join(missing)}")
    if min(swing_left, swing_right, atr_period, volatility_period) < 1:
        raise ValueError("Feature periods and swing windows must be positive")

    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any():
        raise ValueError("Invalid timestamps in feature input")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise ValueError("Duplicate timestamps in feature input")
    for column in ("open", "high", "low", "close"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any():
            raise ValueError(f"Non-numeric values in {column}")
    if (data["high"] < data["low"]).any():
        raise ValueError("High is below low")

    previous_close = data["close"].shift(1)
    true_range = pd.concat(
        [
            data["high"] - data["low"],
            (data["high"] - previous_close).abs(),
            (data["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    data["true_range"] = true_range
    data[f"atr_{atr_period}"] = true_range.rolling(
        atr_period, min_periods=atr_period
    ).mean()
    log_return = (data["close"] / data["close"].shift(1)).apply(
        lambda value: float("nan") if value <= 0 else __import__("math").log(value)
    )
    data[f"realized_volatility_{volatility_period}"] = (
        log_return.rolling(volatility_period, min_periods=volatility_period).std()
    )
    data["candle_range"] = data["high"] - data["low"]
    data["body_size"] = (data["close"] - data["open"]).abs()

    swings: list[dict] = []
    for pivot in range(swing_left, len(data) - swing_right - 1):
        left = data.iloc[pivot - swing_left:pivot]
        right = data.iloc[pivot + 1:pivot + swing_right + 1]
        current = data.iloc[pivot]
        confirmation = data.iloc[pivot + swing_right]\n        # OHLC timestamps mark candle opens: the confirmation candle is only\n        # fully known at the following candle open. The final row cannot confirm a swing.\n        available = data.iloc[pivot + swing_right + 1]
        is_high = current["high"] > left["high"].max() and current["high"] > right["high"].max()
        is_low = current["low"] < left["low"].min() and current["low"] < right["low"].min()
        common = {
            "pivot_time": current["time"],
            "confirmed_at": available["time"],
            "pivot_index": pivot,
            "confirmation_index": pivot + swing_right,
            "left_bars": swing_left,
            "right_bars": swing_right,
        }
        if is_high:
            swings.append({**common, "event_type": "SWING_HIGH", "price": float(current["high"])})
        if is_low:
            swings.append({**common, "event_type": "SWING_LOW", "price": float(current["low"])})

    swing_columns = [
        "pivot_time", "confirmed_at", "pivot_index", "confirmation_index",
        "left_bars", "right_bars", "event_type", "price",
    ]
    swing_frame = pd.DataFrame(swings, columns=swing_columns)
    return data, swing_frame
