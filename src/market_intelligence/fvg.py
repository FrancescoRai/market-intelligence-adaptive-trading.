"""Causal three-candle Fair Value Gap detection."""
from __future__ import annotations
import math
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


def track_fvg_interactions(bars: pd.DataFrame, fvg_events: pd.DataFrame) -> pd.DataFrame:
    """Emit first-touch and subsequent zone-interaction events for known FVGs.

    Only completed bars are considered. A bar's OHLC becomes observable at
    the next observed bar open, so every interaction uses that timestamp as
    available_at. Events describe price geometry; they do not label a zone
    mitigated, invalidated, or actionable.
    """
    columns = [
        "interaction_id", "fvg_id", "event_type", "direction", "lower",
        "upper", "midpoint", "event_time", "available_at", "bar_high",
        "bar_low", "bar_close", "range_spanned_in_bar", "source_timeframe",
        "source",
    ]
    if bars.empty or fvg_events.empty:
        return pd.DataFrame(columns=columns)

    required_bars = {"time", "high", "low", "close"}
    if missing := sorted(required_bars.difference(bars.columns)):
        raise ValueError(f"Missing FVG interaction bar columns: {', '.join(missing)}")
    required_events = {"fvg_id", "direction", "lower", "upper", "available_at"}
    if missing := sorted(required_events.difference(fvg_events.columns)):
        raise ValueError(f"Missing FVG event columns: {', '.join(missing)}")

    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    for field in ("high", "low", "close"):
        data[field] = pd.to_numeric(data[field], errors="coerce")
    if data["time"].isna().any() or data[["high", "low", "close"]].isna().any().any():
        raise ValueError("Invalid timestamps or OHLC values in FVG interaction input")
    if not all(math.isfinite(float(value)) for value in data[["high", "low", "close"]].to_numpy().ravel()):
        raise ValueError("Non-finite OHLC values in FVG interaction input")
    if data["time"].duplicated().any():
        raise ValueError("Duplicate timestamps in FVG interaction input")
    if (data["high"] < data["low"]).any():
        raise ValueError("High is below low in FVG interaction input")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)

    events = fvg_events.copy()
    events["available_at"] = pd.to_datetime(
        events["available_at"], utc=True, errors="coerce"
    )
    if events["available_at"].isna().any():
        raise ValueError("Invalid FVG available_at timestamp")
    if events["fvg_id"].isna().any() or events["fvg_id"].duplicated().any():
        raise ValueError("Missing or duplicate FVG identity")
    records = []

    for gap in events.sort_values("available_at").to_dict(orient="records"):
        direction = str(gap["direction"])
        lower, upper = float(gap["lower"]), float(gap["upper"])
        if (direction not in ("BULLISH", "BEARISH") or not math.isfinite(lower)
                or not math.isfinite(upper) or lower >= upper):
            raise ValueError("Invalid FVG direction or boundaries")
        raw_midpoint = gap.get("midpoint")
        midpoint = float(raw_midpoint) if pd.notna(raw_midpoint) else (lower + upper) / 2
        if not math.isfinite(midpoint) or not lower <= midpoint <= upper:
            raise ValueError("Invalid FVG midpoint")
        source_timeframe = gap.get("source_timeframe", "UNKNOWN")
        source = gap.get("source", "UNKNOWN")
        emitted = set()
        eligible = data.loc[
            (data["time"] >= gap["available_at"]) & data["available_at"].notna()
        ]
        for bar in eligible.to_dict(orient="records"):
            high, low, close = float(bar["high"]), float(bar["low"]), float(bar["close"])
            event_types = []
            overlaps_zone = low <= upper and high >= lower
            if overlaps_zone:
                event_types.append("ZONE_INTERACTION")
            if low <= midpoint <= high:
                event_types.append("MIDPOINT_REACHED")
            far_edge_reached = low <= lower if direction == "BULLISH" else high >= upper
            if far_edge_reached:
                event_types.append("FAR_EDGE_REACHED")
            close_beyond_far_edge = close < lower if direction == "BULLISH" else close > upper
            if close_beyond_far_edge:
                event_types.append("CLOSE_BEYOND_FAR_EDGE")

            for event_type in event_types:
                if event_type in emitted:
                    continue
                event_time = bar["time"]
                available_at = bar["available_at"]
                identity = f"{gap['fvg_id']}:{event_type}:{event_time.isoformat()}"
                records.append({
                    "interaction_id": identity,
                    "fvg_id": gap["fvg_id"],
                    "event_type": event_type,
                    "direction": direction,
                    "lower": lower,
                    "upper": upper,
                    "midpoint": midpoint,
                    "event_time": event_time,
                    "available_at": available_at,
                    "bar_high": high,
                    "bar_low": low,
                    "bar_close": close,
                    "range_spanned_in_bar": bool(low <= lower and high >= upper),
                    "source_timeframe": source_timeframe,
                    "source": source,
                })
                emitted.add(event_type)

    return pd.DataFrame(records, columns=columns)
