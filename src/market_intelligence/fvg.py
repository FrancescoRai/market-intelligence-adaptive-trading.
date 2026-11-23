"""Causal three-candle Fair Value Gap detection."""
from __future__ import annotations
import pandas as pd


def detect_fair_value_gaps(bars: pd.DataFrame) -> pd.DataFrame:
    """Detect three-candle imbalances, usable only at the next bar open.

    Bullish: third candle low > first candle high.
    Bearish: third candle high < first candle low.
    MT5 timestamps are candle opens; the next bar open is the first point at
    which the third candle's completed OHLC is known.
    """
    columns = ["fvg_id", "direction", "lower", "upper", "midpoint",
               "first_candle_time", "middle_candle_time", "third_candle_time",
               "available_at", "source_timeframe", "source"]
    required = {"time", "high", "low"}
    if missing := sorted(required.difference(bars.columns)):
        raise ValueError(f"Missing FVG input columns: {', '.join(sorted(missing))}")
    if bars.empty or len(bars) < 4:
        return pd.DataFrame(columns=columns)
    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    for field in ("high", "low"):
        data[field] = pd.to_numeric(data[field], errors="coerce")
    if data["time"].isna().any() or data[["high", "low"]].isna().any().any():
        raise ValueError("Invalid timestamps or OHLC values in FVG input")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise ValueError("Duplicate timestamps in FVG input")
    if (data["high"] < data["low"]).any():
        raise ValueError("High is below low in FVG input")
    timeframe = str(data["timeframe"].iloc[0]) if "timeframe" in data.columns else "UNKNOWN"
    source = str(data["source"].iloc[0]) if "source" in data.columns else "UNKNOWN"
    records = []
    # i is the third candle; i+1 is the first observable timestamp.
    for i in range(2, len(data) - 1):
        first, middle, third = data.iloc[i - 2], data.iloc[i - 1], data.iloc[i]
        direction, lower, upper = None, None, None
        if float(third["low"]) > float(first["high"]):
            direction, lower, upper = "BULLISH", float(first["high"]), float(third["low"])
        elif float(third["high"]) < float(first["low"]):
            direction, lower, upper = "BEARISH", float(third["high"]), float(first["low"])
        if direction:
            available_at = data.iloc[i + 1]["time"]
            identity = f"{direction}:{first['time'].isoformat()}:{third['time'].isoformat()}"
            records.append({
                "fvg_id": identity, "direction": direction, "lower": lower,
                "upper": upper, "midpoint": (lower + upper) / 2,
                "first_candle_time": first["time"],
                "middle_candle_time": middle["time"],
                "third_candle_time": third["time"],
                "available_at": available_at, "source_timeframe": timeframe,
                "source": source,
            })
    return pd.DataFrame(records, columns=columns)
