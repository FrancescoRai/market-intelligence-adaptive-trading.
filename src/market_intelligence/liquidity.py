"""Point-in-time previous-period liquidity reference levels.

Periods are UTC calendar periods because broker/session calendars and
instrument-specific trading-day boundaries are not yet configured.
"""
from __future__ import annotations

import pandas as pd


def build_previous_period_levels(frame: pd.DataFrame) -> pd.DataFrame:
    required = {"time", "high", "low"}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Missing liquidity input columns: {', '.join(missing)}")
    columns = [
        "level_id", "period_type", "level_type", "price", "reference_period",
        "available_at", "source_timeframe", "source",
    ]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any():
        raise ValueError("Invalid timestamps in liquidity input")
    for field in ("high", "low"):
        data[field] = pd.to_numeric(data[field], errors="coerce")
        if data[field].isna().any():
            raise ValueError(f"Invalid {field} values in liquidity input")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise ValueError("Duplicate timestamps in liquidity input")
    if (data["high"] < data["low"]).any():
        raise ValueError("High is below low")

    data["source_timeframe"] = (
        str(data["timeframe"].iloc[0]) if "timeframe" in data.columns and not data.empty else "UNKNOWN"
    )
    data["source"] = (
        str(data["source"].iloc[0]) if "source" in data.columns and not data.empty else "UNKNOWN"
    )

    specs = {
        "DAY": data["time"].dt.strftime("%Y-%m-%d"),
        "WEEK": data["time"].dt.strftime("%G-W%V"),
        "MONTH": data["time"].dt.strftime("%Y-%m"),
    }
    records = []
    for period_type, period_keys in specs.items():
        work = data.assign(_period=period_keys)
        groups = list(work.groupby("_period", sort=True))
        for index in range(len(groups) - 1):
            period_key, period_frame = groups[index]
            _, next_frame = groups[index + 1]
            available_at = next_frame["time"].iloc[0]
            high_row = period_frame.loc[period_frame["high"].idxmax()]
            low_row = period_frame.loc[period_frame["low"].idxmin()]
            for level_type, row, value in (
                (f"PREVIOUS_{period_type}_HIGH", high_row, high_row["high"]),
                (f"PREVIOUS_{period_type}_LOW", low_row, low_row["low"]),
            ):
                records.append({
                    "level_id": f"{period_type}:{period_key}:{level_type}",
                    "period_type": period_type,
                    "level_type": level_type,
                    "price": float(value),
                    "reference_period": period_key,
                    "available_at": available_at,
                    "source_timeframe": row["source_timeframe"],
                    "source": row["source"],
                })
    result = pd.DataFrame(records, columns=columns)
    if not result.empty:
        result = result.sort_values(["available_at", "period_type", "level_type"]).reset_index(drop=True)
    return result


def build_swing_liquidity_levels(
    bars: pd.DataFrame,
    swings: pd.DataFrame,
    *,
    tick_size: float | None = None,
    tolerance_ticks: float = 2.0,
    atr_column: str | None = None,
    tolerance_atr: float = 0.05,
) -> pd.DataFrame:
    """Cluster nearby confirmed swing pivots into candidate liquidity pools.

    The tolerance is max(tick_size * tolerance_ticks, ATR_at_confirmation *
    tolerance_atr). If neither source is supplied, exact-price clustering only.
    Pool availability is the latest member's confirmation timestamp.
    """
    columns = [
        "level_id", "level_type", "price", "tolerance", "member_count",
        "member_pivot_times", "available_at", "source_timeframe", "source",
    ]
    if tolerance_ticks < 0 or tolerance_atr < 0:
        raise ValueError("Liquidity tolerances cannot be negative")
    if tick_size is not None and tick_size <= 0:
        raise ValueError("tick_size must be positive")
    if swings.empty:
        return pd.DataFrame(columns=columns)
    required_swings = {"pivot_time", "confirmed_at", "event_type", "price"}
    if missing := sorted(required_swings.difference(swings.columns)):
        raise ValueError(f"Missing swing columns: {', '.join(missing)}")
    required_bars = {"time"}
    if missing := sorted(required_bars.difference(bars.columns)):
        raise ValueError(f"Missing bar columns: {', '.join(missing)}")

    pivot_data = swings.copy()
    pivot_data["pivot_time"] = pd.to_datetime(pivot_data["pivot_time"], utc=True)
    pivot_data["confirmed_at"] = pd.to_datetime(pivot_data["confirmed_at"], utc=True)
    pivot_data["price"] = pd.to_numeric(pivot_data["price"], errors="coerce")
    if pivot_data["price"].isna().any():
        raise ValueError("Invalid swing prices")
    market = bars.copy()
    market["time"] = pd.to_datetime(market["time"], utc=True)
    if atr_column and atr_column not in market.columns:
        raise ValueError(f"ATR column not found: {atr_column}")
    market = market.sort_values("time").reset_index(drop=True)

    records = []
    for kind, level_type in (("SWING_HIGH", "EQUAL_HIGHS_POOL"), ("SWING_LOW", "EQUAL_LOWS_POOL")):
        subset = pivot_data.loc[pivot_data["event_type"] == kind].sort_values("confirmed_at")
        clusters: list[list[dict]] = []
        for row in subset.to_dict("records"):
            available = row["confirmed_at"]
            tolerance_parts = []
            if tick_size is not None:
                tolerance_parts.append(tick_size * tolerance_ticks)
            if atr_column:
                eligible = market.loc[market["time"] <= available]
                if not eligible.empty and pd.notna(eligible.iloc[-1][atr_column]):
                    tolerance_parts.append(float(eligible.iloc[-1][atr_column]) * tolerance_atr)
            tolerance = max(tolerance_parts, default=0.0)
            matched = None
            for cluster in clusters:
                center = sum(item["price"] for item in cluster) / len(cluster)
                cluster_tolerance = max([item["tolerance"] for item in cluster] + [tolerance])
                if abs(float(row["price"]) - center) <= cluster_tolerance:
                    matched = cluster
                    break
            member = {
                "price": float(row["price"]), "pivot_time": row["pivot_time"],
                "confirmed_at": available, "tolerance": tolerance,
            }
            if matched is None:
                clusters.append([member])
            else:
                matched.append(member)

        for cluster in clusters:
            if len(cluster) < 2:
                continue
            price = sum(item["price"] for item in cluster) / len(cluster)
            available_at = max(item["confirmed_at"] for item in cluster)
            member_times = [item["pivot_time"].isoformat() for item in cluster]
            source_timeframe = str(bars["timeframe"].iloc[0]) if "timeframe" in bars.columns else "UNKNOWN"
            source = str(bars["source"].iloc[0]) if "source" in bars.columns else "UNKNOWN"
            identity = "|".join(member_times)
            records.append({
                "level_id": f"{level_type}:{identity}",
                "level_type": level_type, "price": price,
                "tolerance": max(item["tolerance"] for item in cluster),
                "member_count": len(cluster), "member_pivot_times": member_times,
                "available_at": available_at, "source_timeframe": source_timeframe,
                "source": source,
            })
    result = pd.DataFrame(records, columns=columns)
    if not result.empty:
        result = result.sort_values("available_at").reset_index(drop=True)
    return result


def track_liquidity_level_states(
    bars: pd.DataFrame,
    levels: pd.DataFrame,
) -> pd.DataFrame:
    """Emit point-in-time state transitions for candidate levels.

    First touch -> TESTED; wick beyond with close back inside -> SWEPT;
    close beyond -> BROKEN. INVALIDATED is intentionally not inferred without
    an explicit invalidation rule.
    """
    columns = [
        "level_id", "event_time", "state", "level_price", "bar_high",
        "bar_low", "bar_close", "reason",
    ]
    if bars.empty or levels.empty:
        return pd.DataFrame(columns=columns)
    required_bars = {"time", "high", "low", "close"}
    required_levels = {"level_id", "level_type", "price", "tolerance", "available_at"}
    if missing := sorted(required_bars.difference(bars.columns)):
        raise ValueError(f"Missing bar columns: {', '.join(missing)}")
    if missing := sorted(required_levels.difference(levels.columns)):
        raise ValueError(f"Missing level columns: {', '.join(missing)}")

    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True)
    data = data.sort_values("time").reset_index(drop=True)
    refs = levels.copy()
    refs["available_at"] = pd.to_datetime(refs["available_at"], utc=True)
    refs = refs.sort_values("available_at")
    output = []
    for level in refs.to_dict("records"):
        state = "ACTIVE"
        available = level["available_at"]
        price, tolerance = float(level["price"]), float(level["tolerance"])
        high_type = "HIGH" in str(level["level_type"])
        for index in range(1, len(data)):
            # At this bar open, the preceding bar's completed OHLC is known.
            observed_at = data.iloc[index]["time"]
            bar = data.iloc[index - 1]
            if observed_at < available or state in ("SWEPT", "BROKEN", "INVALIDATED"):
                continue
            high, low, close = float(bar["high"]), float(bar["low"]), float(bar["close"])
            touched = low <= price + tolerance and high >= price - tolerance
            breached = high > price + tolerance if high_type else low < price - tolerance
            closed_beyond = close > price + tolerance if high_type else close < price - tolerance
            new_state, reason = None, None
            if closed_beyond:
                new_state, reason = "BROKEN", "CLOSE_BEYOND_LEVEL"
            elif breached and (close <= price if high_type else close >= price):
                new_state, reason = "SWEPT", "WICK_BREACH_AND_CLOSE_BACK"
            elif touched and state == "ACTIVE":
                new_state, reason = "TESTED", "FIRST_LEVEL_INTERACTION"
            if new_state and new_state != state:
                state = new_state
                output.append({
                    "level_id": level["level_id"], "event_time": observed_at,
                    "state": state, "level_price": price, "bar_high": high,
                    "bar_low": low, "bar_close": close, "reason": reason,
                })
    return pd.DataFrame(output, columns=columns)
