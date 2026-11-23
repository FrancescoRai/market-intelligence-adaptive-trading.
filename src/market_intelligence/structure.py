"""Causal market-structure labels and break events built from confirmed swings."""
from __future__ import annotations

import pandas as pd


def classify_swings(swings: pd.DataFrame) -> pd.DataFrame:
    """Label confirmed highs/lows relative to the previous swing of same type."""
    required = {"pivot_time", "confirmed_at", "event_type", "price"}
    missing = sorted(required.difference(swings.columns))
    if missing:
        raise ValueError(f"Missing swing columns: {', '.join(missing)}")
    result = swings.copy()
    if result.empty:
        result["structure_label"] = pd.Series(dtype="object")
        return result
    result["confirmed_at"] = pd.to_datetime(result["confirmed_at"], utc=True)
    result = result.sort_values(["confirmed_at", "pivot_time"]).reset_index(drop=True)
    previous: dict[str, float] = {}
    labels = []
    for row in result.itertuples(index=False):
        kind = str(row.event_type)
        price = float(row.price)
        prior = previous.get(kind)
        if prior is None:
            label = "FIRST_HIGH" if kind == "SWING_HIGH" else "FIRST_LOW"
        elif price > prior:
            label = "HH" if kind == "SWING_HIGH" else "HL"
        elif price < prior:
            label = "LH" if kind == "SWING_HIGH" else "LL"
        else:
            label = "EQH" if kind == "SWING_HIGH" else "EQL"
        previous[kind] = price
        labels.append(label)
    result["structure_label"] = labels
    return result


def detect_structure_breaks(bars: pd.DataFrame, swings: pd.DataFrame) -> pd.DataFrame:
    """Detect close-crossings of the latest confirmed swing levels without look-ahead."""
    required_bars = {"time", "close"}
    required_swings = {"confirmed_at", "event_type", "price", "pivot_time"}
    if missing := sorted(required_bars.difference(bars.columns)):
        raise ValueError(f"Missing bar columns: {', '.join(missing)}")
    if missing := sorted(required_swings.difference(swings.columns)):
        raise ValueError(f"Missing swing columns: {', '.join(missing)}")

    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True)
    data = data.sort_values("time").reset_index(drop=True)
    events = swings.copy()
    if events.empty or data.empty:
        return pd.DataFrame(columns=[
            "event_time", "level_pivot_time", "level_price", "event_type",
            "structure_event", "prior_trend", "resulting_trend",
        ])
    events["confirmed_at"] = pd.to_datetime(events["confirmed_at"], utc=True)
    events = events.sort_values("confirmed_at").reset_index(drop=True)

    active_high = None
    active_low = None
    consumed_high = set()
    consumed_low = set()
    event_cursor = 0
    trend: str | None = None
    output = []
    previous_close = None

    for bar in data.itertuples(index=False):
        timestamp = bar.time
        while event_cursor < len(events) and events.iloc[event_cursor]["confirmed_at"] <= timestamp:
            swing = events.iloc[event_cursor]
            level = {
                "pivot_time": swing["pivot_time"],
                "price": float(swing["price"]),
                "confirmed_at": swing["confirmed_at"],
            }
            if swing["event_type"] == "SWING_HIGH":
                active_high = level
            elif swing["event_type"] == "SWING_LOW":
                active_low = level
            event_cursor += 1

        close = float(bar["close"])
        if previous_close is not None and active_high is not None:
            key = (str(active_high["pivot_time"]), active_high["price"])
            if key not in consumed_high and previous_close <= active_high["price"] < close:
                prior = trend
                kind = "BULLISH_BOS" if trend == "BULLISH" else (
                    "BULLISH_CHOCH" if trend == "BEARISH" else "BULLISH_INITIAL_BREAK"
                )
                trend = "BULLISH"
                consumed_high.add(key)
                output.append({
                    "event_time": timestamp, "level_pivot_time": active_high["pivot_time"],
                    "level_price": active_high["price"], "event_type": "BREAK_ABOVE_SWING_HIGH",
                    "structure_event": kind, "prior_trend": prior, "resulting_trend": trend,
                })
        if previous_close is not None and active_low is not None:
            key = (str(active_low["pivot_time"]), active_low["price"])
            if key not in consumed_low and previous_close >= active_low["price"] > close:
                prior = trend
                kind = "BEARISH_BOS" if trend == "BEARISH" else (
                    "BEARISH_CHOCH" if trend == "BULLISH" else "BEARISH_INITIAL_BREAK"
                )
                trend = "BEARISH"
                consumed_low.add(key)
                output.append({
                    "event_time": timestamp, "level_pivot_time": active_low["pivot_time"],
                    "level_price": active_low["price"], "event_type": "BREAK_BELOW_SWING_LOW",
                    "structure_event": kind, "prior_trend": prior, "resulting_trend": trend,
                })
        previous_close = close

    return pd.DataFrame(output, columns=[
        "event_time", "level_pivot_time", "level_price", "event_type",
        "structure_event", "prior_trend", "resulting_trend",
    ])
