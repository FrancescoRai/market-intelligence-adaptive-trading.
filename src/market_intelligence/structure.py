"""Causal market-structure labels and break events."""
from __future__ import annotations

import pandas as pd


def _require_timezone_aware(values, label):
    for index, value in enumerate(values):
        try:
            stamp = pd.Timestamp(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{label} contains invalid timestamp at index {index}") from exc
        if pd.isna(stamp) or stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError(f"{label} requires timezone-aware timestamps")


def classify_swings(swings: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(swings, pd.DataFrame):
        raise ValueError("swings must be a DataFrame")
    result = swings.copy()
    if result.empty:
        result["structure_label"] = pd.Series(dtype="object")
        return result
    required = {"pivot_time", "confirmed_at", "event_type", "price"}
    missing = sorted(required.difference(result.columns))
    if missing:
        raise ValueError(f"Missing swing columns: {', '.join(missing)}")
    _require_timezone_aware(result["pivot_time"].tolist(), "pivot_time")
    _require_timezone_aware(result["confirmed_at"].tolist(), "confirmed_at")
    result["pivot_time"] = pd.to_datetime(result["pivot_time"], utc=True)
    result["confirmed_at"] = pd.to_datetime(result["confirmed_at"], utc=True)
    if (result["pivot_time"] > result["confirmed_at"]).any():
        raise ValueError("pivot_time cannot follow confirmation time")
    result = result.sort_values(["confirmed_at", "pivot_time"]).reset_index(drop=True)
    previous: dict[str, float] = {}
    labels = []
    for row in result.itertuples(index=False):
        kind, price = str(row.event_type), float(row.price)
        prior = previous.get(kind)
        if kind not in ("SWING_HIGH", "SWING_LOW"):
            raise ValueError(f"Unsupported swing type: {kind}")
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
    if not isinstance(bars, pd.DataFrame) or not isinstance(swings, pd.DataFrame):
        raise ValueError("bars and swings must be DataFrames")
    required_bars = {"time", "close"}
    columns = ["event_time", "level_pivot_time", "level_price", "event_type",
               "structure_event", "prior_trend", "resulting_trend"]
    if missing := sorted(required_bars.difference(bars.columns)):
        if bars.empty:
            return pd.DataFrame(columns=columns)
        raise ValueError(f"Missing bar columns: {', '.join(missing)}")
    if bars.empty:
        return pd.DataFrame(columns=columns)
    if swings.empty:
        return pd.DataFrame(columns=columns)
    required_swings = {"confirmed_at", "event_type", "price", "pivot_time"}
    if missing := sorted(required_swings.difference(swings.columns)):
        raise ValueError(f"Missing swing columns: {', '.join(missing)}")
    data = bars.copy()
    _require_timezone_aware(data["time"].tolist(), "bar time")
    _require_timezone_aware(swings["pivot_time"].tolist(), "swing pivot_time")
    _require_timezone_aware(swings["confirmed_at"].tolist(), "swing confirmed_at")
    data["time"] = pd.to_datetime(data["time"], utc=True)
    data["close"] = pd.to_numeric(data["close"], errors="coerce")
    if data["time"].isna().any() or data["close"].isna().any():
        raise ValueError("Invalid bar timestamps or closes")
    data = data.sort_values("time").reset_index(drop=True)
    events = swings.copy()
    if events.empty or len(data) < 2:
        return pd.DataFrame(columns=columns)
    events["pivot_time"] = pd.to_datetime(events["pivot_time"], utc=True)
    events["confirmed_at"] = pd.to_datetime(events["confirmed_at"], utc=True)
    if (events["pivot_time"] > events["confirmed_at"]).any():
        raise ValueError("swing pivot_time cannot follow confirmation time")
    events = events.sort_values("confirmed_at").reset_index(drop=True)

    active = {"SWING_HIGH": None, "SWING_LOW": None}
    consumed: set[tuple] = set()
    cursor, trend, output = 0, None, []
    previous_close = None

    # At each bar open, the preceding bar's close has become observable.
    for index in range(1, len(data)):
        timestamp = data.iloc[index]["time"]
        current_close = float(data.iloc[index - 1]["close"])
        while cursor < len(events) and events.iloc[cursor]["confirmed_at"] <= timestamp:
            swing = events.iloc[cursor]
            kind = swing["event_type"]
            if kind not in active:
                raise ValueError(f"Unsupported swing type: {kind}")
            active[kind] = {
                "pivot_time": swing["pivot_time"], "price": float(swing["price"])
            }
            cursor += 1

        if previous_close is not None:
            for swing_type, direction in (("SWING_HIGH", "BULLISH"), ("SWING_LOW", "BEARISH")):
                level = active[swing_type]
                if level is None:
                    continue
                key = (swing_type, str(level["pivot_time"]), level["price"])
                crossed = (
                    previous_close <= level["price"] < current_close
                    if direction == "BULLISH"
                    else previous_close >= level["price"] > current_close
                )
                if key in consumed or not crossed:
                    continue
                prior = trend
                if direction == "BULLISH":
                    label = "BULLISH_BOS" if trend == "BULLISH" else (
                        "BULLISH_CHOCH" if trend == "BEARISH" else "BULLISH_INITIAL_BREAK"
                    )
                else:
                    label = "BEARISH_BOS" if trend == "BEARISH" else (
                        "BEARISH_CHOCH" if trend == "BULLISH" else "BEARISH_INITIAL_BREAK"
                    )
                trend = direction
                consumed.add(key)
                output.append({
                    "event_time": timestamp, "level_pivot_time": level["pivot_time"],
                    "level_price": level["price"],
                    "event_type": "BREAK_ABOVE_SWING_HIGH" if direction == "BULLISH"
                                  else "BREAK_BELOW_SWING_LOW",
                    "structure_event": label, "prior_trend": prior,
                    "resulting_trend": trend,
                })
        previous_close = current_close
    return pd.DataFrame(output, columns=columns)
