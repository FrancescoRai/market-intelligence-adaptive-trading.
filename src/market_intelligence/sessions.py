"""Broker-configurable, timezone-aware intraday session ranges."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


def build_session_levels(
    frame: pd.DataFrame,
    sessions: dict[str, dict[str, str]],
) -> pd.DataFrame:
    """Build completed session high/low levels from explicit local-time windows.

    Each session definition requires timezone, start and end (HH:MM). The
    session end becomes available at the first observed bar open at/after it.
    No default broker session times are assumed.
    """
    columns = [
        "level_id", "session_name", "level_type", "price", "session_date",
        "timezone", "session_start", "session_end", "available_at",
        "source_timeframe", "source",
    ]
    if frame.empty or not sessions:
        return pd.DataFrame(columns=columns)
    required = {"time", "high", "low"}
    if missing := sorted(required.difference(frame.columns)):
        raise ValueError(f"Missing session input columns: {', '.join(missing)}")
    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("Invalid or duplicate session timestamps")
    data = data.sort_values("time").reset_index(drop=True)
    data["high"] = pd.to_numeric(data["high"], errors="coerce")
    data["low"] = pd.to_numeric(data["low"], errors="coerce")
    if data[["high", "low"]].isna().any().any() or (data["high"] < data["low"]).any():
        raise ValueError("Invalid session OHLC extremes")

    records = []
    for name, definition in sessions.items():
        try:
            zone = ZoneInfo(definition["timezone"])
            start = time.fromisoformat(definition["start"])
            end = time.fromisoformat(definition["end"])
        except (KeyError, ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError(f"Invalid session definition for {name}: {exc}") from exc
        local = data["time"].dt.tz_convert(zone)
        session_dates = []
        for stamp in local:
            local_date = stamp.date()
            local_time = stamp.time().replace(tzinfo=None)
            overnight = start > end
            inside = (
                local_time >= start or local_time < end
                if overnight else start <= local_time < end
            )
            if not inside:
                session_dates.append(None)
            elif overnight and local_time < end:
                session_dates.append(local_date - timedelta(days=1))
            else:
                session_dates.append(local_date)
        data["_session_date"] = session_dates
        for session_date, group in data.loc[data["_session_date"].notna()].groupby("_session_date"):
            end_date = session_date + timedelta(days=1) if start > end else session_date
            naive_end = datetime.combine(end_date, end)
            localized_end = pd.Timestamp(naive_end).tz_localize(
                zone, ambiguous="raise", nonexistent="raise"
            ).tz_convert("UTC")
            future = data.loc[data["time"] >= localized_end, "time"]
            if future.empty:
                continue
            available_at = future.iloc[0]
            high_row = group.loc[group["high"].idxmax()]
            low_row = group.loc[group["low"].idxmin()]
            timeframe = str(group["timeframe"].iloc[0]) if "timeframe" in group else "UNKNOWN"
            source = str(group["source"].iloc[0]) if "source" in group else "UNKNOWN"
            for level_type, row, value in (
                ("SESSION_HIGH", high_row, high_row["high"]),
                ("SESSION_LOW", low_row, low_row["low"]),
            ):
                records.append({
                    "level_id": f"SESSION:{name}:{session_date}:{level_type}",
                    "session_name": name, "level_type": level_type,
                    "price": float(value), "session_date": str(session_date),
                    "timezone": definition["timezone"],
                    "session_start": datetime.combine(session_date, start).isoformat(),
                    "session_end": naive_end.isoformat(),
                    "available_at": available_at,
                    "source_timeframe": timeframe, "source": source,
                })
    result = pd.DataFrame(records, columns=columns)
    if not result.empty:
        result = result.sort_values(["available_at", "session_name", "level_type"]).reset_index(drop=True)
    return result
