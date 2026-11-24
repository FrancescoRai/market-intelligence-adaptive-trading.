"""Session Initial Balance levels from completed OHLC bars.

The Initial Balance is measured over an explicit opening duration. Coverage is
only COMPLETE when every expected bar is present and its close is proven by
the next expected bar timestamp. No acceptance/rejection is inferred.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
import hashlib
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


IB_SCHEMA_VERSION = "initial-balance-ohlc/0.1.0"
IB_NAMESPACE = "INITIAL_BALANCE_OHLC"
COLUMNS = [
    "initial_balance_id", "instrument", "source", "detector_version",
    "metric_namespace", "session_name", "session_date", "timezone",
    "session_start", "session_end", "ib_start", "ib_end",
    "initial_balance_minutes", "bar_interval_minutes", "status",
    "observed_bar_count", "expected_bar_count", "coverage_ratio",
    "ib_high", "ib_low", "ib_mid", "ib_range", "tick_size", "ib_range_ticks",
    "last_bar_open_time", "available_at", "derived_at", "algorithm_version",
]


def build_session_initial_balance(
    frame: pd.DataFrame,
    sessions: dict[str, dict[str, str]],
    *,
    instrument: str,
    as_of: str,
    initial_balance_minutes: int = 60,
    bar_interval_minutes: int,
    tick_size: float,
    source: str = "OHLC_BAR_RANGE",
) -> pd.DataFrame:
    """Build point-in-time session IB levels with explicit bar completeness checks."""
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("Initial Balance instrument is required")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Initial Balance source is required")
    for value, name in ((initial_balance_minutes, "initial_balance_minutes"),
                        (bar_interval_minutes, "bar_interval_minutes")):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if initial_balance_minutes % bar_interval_minutes != 0:
        raise ValueError("Initial Balance duration must be divisible by bar_interval_minutes")
    try:
        tick = float(tick_size)
    except (TypeError, ValueError) as exc:
        raise ValueError("Initial Balance tick_size must be finite and positive") from exc
    if not math.isfinite(tick) or tick <= 0:
        raise ValueError("Initial Balance tick_size must be finite and positive")
    if not sessions:
        return pd.DataFrame(columns=COLUMNS)
    required = {"time", "high", "low"}
    if missing := sorted(required.difference(frame.columns)):
        missing_text = ", ".join(missing)
        raise ValueError(f"Missing Initial Balance input columns: {missing_text}")

    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("Initial Balance timestamps must be valid and unique")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)
    data["high"] = pd.to_numeric(data["high"], errors="coerce")
    data["low"] = pd.to_numeric(data["low"], errors="coerce")
    completed = data.loc[data["available_at"].notna()].copy()
    if not completed.empty:
        values = completed[["high", "low"]].to_numpy(dtype=float)
        if not all(math.isfinite(float(value)) for value in values.flat):
            raise ValueError("Completed Initial Balance bars require finite high/low")
        if (completed["high"] < completed["low"]).any():
            raise ValueError("Initial Balance input contains high below low")

    cutoff = pd.Timestamp(as_of)
    if pd.isna(cutoff):
        raise ValueError("Invalid Initial Balance as_of timestamp")
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    completed = completed.loc[completed["available_at"] <= cutoff]
    records: list[dict] = []
    interval = pd.Timedelta(minutes=bar_interval_minutes)

    for session_name, definition in sessions.items():
        try:
            zone = ZoneInfo(definition["timezone"])
            start_time = time.fromisoformat(definition["start"])
            end_time = time.fromisoformat(definition["end"])
            if start_time == end_time:
                raise ValueError("Session start and end must differ")
        except (KeyError, ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError(f"Invalid Initial Balance session {session_name}: {exc}") from exc
        if completed.empty:
            continue
        local = completed["time"].dt.tz_convert(zone)
        session_dates = []
        for stamp in local:
            local_time = stamp.time().replace(tzinfo=None)
            overnight = start_time > end_time
            inside = ((local_time >= start_time or local_time < end_time)
                      if overnight else start_time <= local_time < end_time)
            if not inside:
                session_dates.append(None)
            elif overnight and local_time < end_time:
                session_dates.append(stamp.date() - timedelta(days=1))
            else:
                session_dates.append(stamp.date())
        selected = completed.copy()
        selected["_session_date"] = session_dates
        for session_date in sorted(set(value for value in session_dates if value is not None)):
            session_end_date = session_date + timedelta(days=1) if start_time > end_time else session_date
            try:
                start_local = pd.Timestamp(datetime.combine(session_date, start_time)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
                end_local = pd.Timestamp(datetime.combine(session_end_date, end_time)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Ambiguous/nonexistent Initial Balance session boundary: {exc}") from exc
            session_start = start_local.tz_convert("UTC")
            session_end = end_local.tz_convert("UTC")
            ib_end = session_start + pd.Timedelta(minutes=initial_balance_minutes)
            if ib_end > session_end:
                raise ValueError("Initial Balance duration exceeds configured session duration")
            observed = selected.loc[selected["_session_date"] == session_date].copy()
            elapsed = max(0.0, min((cutoff - session_start).total_seconds(),
                                   (ib_end - session_start).total_seconds()))
            expected_count = int(elapsed // interval.total_seconds())
            expected_opens = [session_start + i * interval for i in range(expected_count)]
            observed_by_time = {row["time"]: row for _, row in observed.iterrows()}
            eligible_rows = []
            coverage_ok = True
            for expected_open in expected_opens:
                row = observed_by_time.get(expected_open)
                if row is None or row["available_at"] != expected_open + interval:
                    coverage_ok = False
                    break
                eligible_rows.append(row)
            if len(eligible_rows) != expected_count:
                coverage_ok = False
            complete_by_clock = cutoff >= ib_end
            if complete_by_clock and expected_count != initial_balance_minutes // bar_interval_minutes:
                coverage_ok = False
            status = ("INSUFFICIENT_DATA" if not coverage_ok else
                      "COMPLETE" if complete_by_clock else "DEVELOPING")
            if eligible_rows:
                ib_high = max(float(row["high"]) for row in eligible_rows)
                ib_low = min(float(row["low"]) for row in eligible_rows)
                ib_mid = (ib_high + ib_low) / 2.0
                ib_range = ib_high - ib_low
                last_row = eligible_rows[-1]
                available_at = last_row["available_at"].isoformat()
                last_open = last_row["time"].isoformat()
            else:
                ib_high = ib_low = ib_mid = ib_range = None
                # The insufficiency assessment itself is known at the analysis cutoff.
                available_at = cutoff.isoformat()
                last_open = None
            identity = (
                f"{instrument}|{session_name}|{session_date}|{source}|{zone.key}|"
                f"{session_start.isoformat()}|{ib_end.isoformat()}|{initial_balance_minutes}|"
                f"{bar_interval_minutes}|{tick}|{IB_SCHEMA_VERSION}"
            )
            ib_id = "ib_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
            records.append({
                "initial_balance_id": ib_id, "instrument": instrument, "source": source,
                "detector_version": IB_SCHEMA_VERSION, "metric_namespace": IB_NAMESPACE,
                "session_name": session_name, "session_date": str(session_date),
                "timezone": zone.key, "session_start": session_start.isoformat(),
                "session_end": session_end.isoformat(), "ib_start": session_start.isoformat(),
                "ib_end": ib_end.isoformat(), "initial_balance_minutes": initial_balance_minutes,
                "bar_interval_minutes": bar_interval_minutes, "status": status,
                "observed_bar_count": len(eligible_rows), "expected_bar_count": expected_count,
                "coverage_ratio": (len(eligible_rows) / expected_count if expected_count else 0.0),
                "ib_high": ib_high, "ib_low": ib_low, "ib_mid": ib_mid, "ib_range": ib_range,
                "tick_size": tick, "ib_range_ticks": (ib_range / tick if ib_range is not None else None),
                "last_bar_open_time": last_open, "available_at": available_at,
                "derived_at": cutoff.isoformat(), "algorithm_version": IB_SCHEMA_VERSION,
            })
    return pd.DataFrame(records, columns=COLUMNS)
