"""Point-in-time daily, weekly and monthly market history summaries."""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


def _period_key(timestamp: pd.Timestamp, period: str) -> str:
    if period == "daily":
        return timestamp.strftime("%Y-%m-%d")
    if period == "weekly":
        iso = timestamp.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    if period == "monthly":
        return timestamp.strftime("%Y-%m")
    raise ValueError(f"Unsupported calendar period: {period}")


def _period_bounds(key: str, period: str, zone: ZoneInfo) -> tuple[pd.Timestamp, pd.Timestamp]:
    if period == "daily":
        start = pd.Timestamp(datetime.strptime(key, "%Y-%m-%d")).tz_localize(zone)
        return start, start + pd.DateOffset(days=1)
    if period == "weekly":
        start_date = datetime.strptime(f"{key}-1", "%G-W%V-%u")
        start = pd.Timestamp(start_date).tz_localize(zone)
        return start, start + pd.DateOffset(weeks=1)
    if period == "monthly":
        start = pd.Timestamp(datetime.strptime(f"{key}-01", "%Y-%m-%d")).tz_localize(zone)
        return start, start + pd.DateOffset(months=1)
    raise ValueError(f"Unsupported calendar period: {period}")


def _summarize_periods(
    data: pd.DataFrame,
    *,
    period: str,
    zone: ZoneInfo,
    cutoff: pd.Timestamp,
    lookback_start: pd.Timestamp,
    timeframe: str,
) -> list[dict]:
    local_times = data["time"].dt.tz_convert(zone)
    keys = local_times.map(lambda value: _period_key(value, period))
    summaries = []
    for key, group in data.assign(_period_key=keys).groupby("_period_key", sort=True):
        group = group.sort_values("time")
        first = group.iloc[0]
        last = group.iloc[-1]
        period_start, period_end = _period_bounds(key, period, zone)
        open_price = float(first["open"])
        close_price = float(last["close"])
        high_price = float(group["high"].max())
        low_price = float(group["low"].min())
        return_pct = (
            (close_price / open_price - 1.0) * 100.0
            if open_price != 0 else None
        )
        item = {
            "period": period,
            "period_key": key,
            "timeframe": timeframe,
            "calendar_timezone": str(zone),
            "calendar_basis": "CALENDAR_PERIOD_NOT_BROKER_SESSION",
            "period_start": period_start.isoformat(),
            "period_end": period_end.isoformat(),
            "period_status": (
                "CALENDAR_WINDOW_ELAPSED"
                if period_end.tz_convert("UTC") <= cutoff
                else "IN_PROGRESS"
            ),
            "coverage_status": (
                "PARTIAL_LOOKBACK"
                if period_start.tz_convert("UTC") < lookback_start
                else "WITHIN_LOOKBACK"
            ),
            "bar_count": int(len(group)),
            "available_at": group["available_at"].max().isoformat(),
            "ohlc": {
                "open": open_price,
                "high": high_price,
                "low": low_price,
                "close": close_price,
            },
            "range_points": high_price - low_price,
            "return_pct": return_pct,
        }
        for field in ("regime", "directional_efficiency", "volatility_ratio"):
            if field in group.columns and pd.notna(last.get(field)):
                value = last[field]
                item[field] = value.item() if hasattr(value, "item") else value
        summaries.append(item)
    return summaries


def build_multi_timeframe_market_history(
    timeframe_frames: dict[str, pd.DataFrame],
    *,
    as_of: str,
    lookback_days: int = 90,
    calendar_timezone: str = "UTC",
) -> dict:
    """Build calendar-period summaries using only bars proven closed by as_of.

    OHLC timestamps identify bar opens. A bar is eligible only when the next
    observed bar open is at or before the cutoff. Daily/weekly/monthly grouping
    uses the declared calendar timezone; it is not a broker-session calendar.
    """
    if not isinstance(lookback_days, int) or isinstance(lookback_days, bool) or lookback_days < 1:
        raise ValueError("lookback_days must be a positive integer")
    if not isinstance(as_of, str) or not as_of.strip():
        raise ValueError("as_of must be a timezone-aware ISO-8601 timestamp")
    cutoff = pd.Timestamp(as_of)
    if cutoff.tzinfo is None:
        raise ValueError("as_of must be a timezone-aware ISO-8601 timestamp")
    cutoff = cutoff.tz_convert("UTC")
    try:
        zone = ZoneInfo(calendar_timezone)
    except (ZoneInfoNotFoundError, TypeError) as exc:
        raise ValueError(f"Unknown IANA calendar timezone: {calendar_timezone}") from exc

    lookback_start = cutoff - pd.Timedelta(days=lookback_days)
    result = {
        "schema_version": "market-history-context/0.1.0",
        "as_of": cutoff.isoformat(),
        "lookback_days": lookback_days,
        "calendar_timezone": calendar_timezone,
        "method": "CLOSED_BARS_ONLY_NEXT_OPEN_AVAILABILITY_NO_LOOKAHEAD",
        "timeframes": {},
        "limitations": [
            "Calendar daily/weekly/monthly periods are not broker trading sessions.",
            "Session boundaries, holidays and early closes require a separate verified instrument calendar.",
            "Historical context is limited to the OHLC/features actually archived and their known availability.",
            "This component summarizes history; it does not infer Wyckoff phases, institutional intent or trade setups.",
        ],
    }

    for timeframe, source in sorted(timeframe_frames.items()):
        if not isinstance(timeframe, str) or not timeframe.strip():
            raise ValueError("Every history timeframe must be a non-empty string")
        if not isinstance(source, pd.DataFrame):
            raise ValueError(f"{timeframe}: history source must be a DataFrame")
        required = {"time", "open", "high", "low", "close"}
        if missing := sorted(required.difference(source.columns)):
            raise ValueError(f"{timeframe}: missing columns {', '.join(sorted(missing))}")
        data = source.copy()
        data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
        if data["time"].isna().any() or data["time"].duplicated().any():
            raise ValueError(f"{timeframe}: invalid or duplicate bar timestamps")
        data = data.sort_values("time").reset_index(drop=True)
        for field in ("open", "high", "low", "close"):
            data[field] = pd.to_numeric(data[field], errors="coerce")
            if data[field].isna().any():
                raise ValueError(f"{timeframe}: non-numeric {field} values")
        if (
            (data["high"] < data["low"])
            | (data["high"] < data["open"])
            | (data["high"] < data["close"])
            | (data["low"] > data["open"])
            | (data["low"] > data["close"])
        ).any():
            raise ValueError(f"{timeframe}: inconsistent OHLC values")

        data["available_at"] = data["time"].shift(-1)
        eligible = data.loc[
            data["available_at"].notna()
            & (data["available_at"] <= cutoff)
            & (data["time"] >= lookback_start)
        ].copy()
        if eligible.empty:
            result["timeframes"][timeframe] = {
                "status": "INSUFFICIENT_DATA",
                "closed_bar_count": 0,
                "history_start": None,
                "history_end": None,
                "daily": [],
                "weekly": [],
                "monthly": [],
            }
            continue

        result["timeframes"][timeframe] = {
            "status": "AVAILABLE",
            "closed_bar_count": int(len(eligible)),
            "history_start": eligible["time"].iloc[0].isoformat(),
            "history_end": eligible["time"].iloc[-1].isoformat(),
            "latest_available_at": eligible["available_at"].iloc[-1].isoformat(),
            "daily": _summarize_periods(
                eligible, period="daily", zone=zone, cutoff=cutoff,
                lookback_start=lookback_start, timeframe=timeframe,
            ),
            "weekly": _summarize_periods(
                eligible, period="weekly", zone=zone, cutoff=cutoff,
                lookback_start=lookback_start, timeframe=timeframe,
            ),
            "monthly": _summarize_periods(
                eligible, period="monthly", zone=zone, cutoff=cutoff,
                lookback_start=lookback_start, timeframe=timeframe,
            ),
        }
    return result
