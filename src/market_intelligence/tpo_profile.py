"""Session TPO profiles derived from completed OHLC bar ranges.

This is a BAR-RANGE TPO PROXY. A bar's high/low interval is treated as touched
price rows for its time bracket. OHLC does not reveal the exact trade path or
every traded price, so this must not be represented as exchange-grade TPO.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
import math
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
import hashlib
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


TPO_SCHEMA_VERSION = "bar-range-tpo/0.1.0"
TPO_NAMESPACE = "BAR_RANGE_TPO_PROXY"

COLUMNS = [
    "profile_id", "instrument", "source", "detector_version",
    "metric_namespace", "session_name", "session_date", "timezone",
    "session_start", "session_end", "bracket_minutes", "bracket_count",
    "bin_index", "price_low", "price_high", "price_center", "tpo_count",
    "tpo_share", "is_poc", "in_value_area", "tpo_poc_price",
    "tpo_vah_price", "tpo_val_price", "value_area_percent", "tie_break",
    "tick_size", "row_size_ticks", "observation_basis",
    "bar_timeframe_proxy", "last_bar_open_time", "available_at",
    "derived_at", "algorithm_version",
]


def _utc(value: str, field: str) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if pd.isna(stamp):
        raise ValueError(f"Invalid {field}")
    return stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")


def _expand_value_area(
    counts: dict[int, int], poc: int, target: Decimal, tie_break: str,
) -> tuple[int, int]:
    low = high = poc
    total = sum(counts.values())
    accumulated = counts[poc]
    while Decimal(accumulated) < Decimal(total) * target and (low > min(counts) or high < max(counts)):
        lower = counts.get(low - 1, 0) if low > min(counts) else -1
        upper = counts.get(high + 1, 0) if high < max(counts) else -1
        if lower > upper:
            low -= 1
            accumulated += lower
        elif upper > lower:
            high += 1
            accumulated += upper
        elif tie_break == "LOWEST_PRICE" and low > min(counts):
            low -= 1
            accumulated += lower
        elif high < max(counts):
            high += 1
            accumulated += upper
        else:
            low -= 1
            accumulated += lower
    return low, high


def build_session_bar_range_tpo(
    frame: pd.DataFrame,
    sessions: dict[str, dict[str, str]],
    *,
    instrument: str,
    as_of: str,
    tick_size: float,
    bracket_minutes: int = 30,
    row_size_ticks: int = 1,
    value_area_percent: float = 0.70,
    tie_break: str = "LOWEST_PRICE",
    source: str = "OHLC_BAR_RANGE",
) -> pd.DataFrame:
    """Build a session TPO proxy from completed OHLC bars and explicit brackets.

    Every bin intersected by a bar's [low, high] is marked once per bracket.
    Bars crossing bracket/session boundaries are rejected because their range
    cannot be assigned to one temporal bracket without inventing a path.
    """
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("TPO instrument is required")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("TPO source is required")
    if isinstance(bracket_minutes, bool) or not isinstance(bracket_minutes, int) or bracket_minutes < 1:
        raise ValueError("bracket_minutes must be a positive integer")
    if isinstance(row_size_ticks, bool) or not isinstance(row_size_ticks, int) or row_size_ticks < 1:
        raise ValueError("row_size_ticks must be a positive integer")
    if tie_break not in {"LOWEST_PRICE", "HIGHEST_PRICE"}:
        raise ValueError("tie_break must be LOWEST_PRICE or HIGHEST_PRICE")
    try:
        tick = Decimal(str(tick_size))
        target = Decimal(str(value_area_percent))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid TPO tick_size or value_area_percent") from exc
    if not tick.is_finite() or tick <= 0:
        raise ValueError("TPO tick_size must be finite and positive")
    if not target.is_finite() or not Decimal("0") < target <= Decimal("1"):
        raise ValueError("TPO value_area_percent must be in (0, 1]")
    if not sessions:
        return pd.DataFrame(columns=COLUMNS)

    required = {"time", "high", "low"}
    if missing := sorted(required.difference(frame.columns)):
        raise ValueError(f"Missing TPO input columns: {', '.join(missing)}")
    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("TPO timestamps must be valid and unique")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)
    cutoff = _utc(as_of, "TPO as_of")
    data = data.loc[data["available_at"].notna() & (data["available_at"] <= cutoff)].copy()
    for column in ("high", "low"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if not data.empty:
        values = data[["high", "low"]].to_numpy(dtype=float)
        if not all(math.isfinite(float(value)) for value in values.flat):
            raise ValueError("Completed TPO bars require finite high/low")
        if (data["high"] < data["low"]).any():
            raise ValueError("TPO input contains high below low")

    width = tick * row_size_ticks
    records: list[dict] = []
    for session_name, definition in sessions.items():
        try:
            zone = ZoneInfo(definition["timezone"])
            start_time = time.fromisoformat(definition["start"])
            end_time = time.fromisoformat(definition["end"])
            if start_time == end_time:
                raise ValueError("TPO session start and end must differ")
        except (KeyError, ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError(f"Invalid TPO session definition for {session_name}: {exc}") from exc
        if data.empty:
            continue

        local_times = data["time"].dt.tz_convert(zone)
        session_dates: list[object] = []
        for stamp in local_times:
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

        selected = data.copy()
        selected["_session_date"] = session_dates
        for session_date, group in selected.loc[selected["_session_date"].notna()].groupby("_session_date"):
            end_date = session_date + timedelta(days=1) if start_time > end_time else session_date
            try:
                start_local = pd.Timestamp(datetime.combine(session_date, start_time)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
                end_local = pd.Timestamp(datetime.combine(end_date, end_time)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Ambiguous/nonexistent TPO session boundary for {session_name}: {exc}") from exc
            session_start = start_local.tz_convert("UTC")
            session_end = end_local.tz_convert("UTC")
            brackets: dict[int, set[int]] = {}
            bracket_end_by_index: dict[int, pd.Timestamp] = {}
            for _, row in group.iterrows():
                bar_open = row["time"]
                bar_available = row["available_at"]
                if bar_open < session_start:
                    raise ValueError("TPO bar opens before the configured session boundary")
                if bar_available > session_end:
                    # The next observation cannot prove this bar closed inside this session.
                    continue
                elapsed_seconds = (bar_open - session_start).total_seconds()
                bracket_index = int(elapsed_seconds // (bracket_minutes * 60))
                bracket_start = session_start + pd.Timedelta(minutes=bracket_index * bracket_minutes)
                bracket_end = min(
                    bracket_start + pd.Timedelta(minutes=bracket_minutes), session_end
                )
                if bar_available > bracket_end:
                    raise ValueError(
                        "TPO bar crosses a bracket boundary; use bars no longer than and aligned to the TPO bracket"
                    )
                low_index = int((Decimal(str(row["low"])) / width).to_integral_value(rounding=ROUND_FLOOR))
                high_index = int((Decimal(str(row["high"])) / width).to_integral_value(rounding=ROUND_FLOOR))
                if high_index < low_index:
                    raise ValueError("Invalid TPO price range")
                brackets.setdefault(bracket_index, set()).update(range(low_index, high_index + 1))
                bracket_end_by_index[bracket_index] = bracket_end

            if not brackets:
                continue
            counts: dict[int, int] = {}
            for touched_bins in brackets.values():
                for index in touched_bins:
                    counts[index] = counts.get(index, 0) + 1
            for index in range(min(counts), max(counts) + 1):
                counts.setdefault(index, 0)
            max_count = max(counts.values())
            poc_candidates = [index for index, value in counts.items() if value == max_count]
            poc = min(poc_candidates) if tie_break == "LOWEST_PRICE" else max(poc_candidates)
            va_low, va_high = _expand_value_area(counts, poc, target, tie_break)
            total_tpo = sum(counts.values())
            latest_bracket = max(brackets)
            latest_bars = group.loc[group["time"].map(
                lambda stamp: int((stamp - session_start).total_seconds() // (bracket_minutes * 60))
                == latest_bracket
            )]
            latest_bar = latest_bars.sort_values("time").iloc[-1]
            identity = (
                f"{instrument}|{session_name}|{session_date}|{source}|{zone.key}|"
                f"{session_start.isoformat()}|{session_end.isoformat()}|{bracket_minutes}|"
                f"{tick}|{row_size_ticks}|{target}|{tie_break}|{TPO_SCHEMA_VERSION}"
            )
            profile_id = "tpo_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]

            def center(index: int) -> float:
                return float((Decimal(index) + Decimal("0.5")) * width)

            for index in sorted(counts):
                records.append({
                    "profile_id": profile_id,
                    "instrument": instrument,
                    "source": source,
                    "detector_version": TPO_SCHEMA_VERSION,
                    "metric_namespace": TPO_NAMESPACE,
                    "session_name": session_name,
                    "session_date": str(session_date),
                    "timezone": zone.key,
                    "session_start": session_start.isoformat(),
                    "session_end": session_end.isoformat(),
                    "bracket_minutes": bracket_minutes,
                    "bracket_count": len(brackets),
                    "bin_index": index,
                    "price_low": float(Decimal(index) * width),
                    "price_high": float((Decimal(index) + Decimal("1")) * width),
                    "price_center": center(index),
                    "tpo_count": counts[index],
                    "tpo_share": counts[index] / total_tpo,
                    "is_poc": index == poc,
                    "in_value_area": va_low <= index <= va_high,
                    "tpo_poc_price": center(poc),
                    "tpo_vah_price": center(va_high),
                    "tpo_val_price": center(va_low),
                    "value_area_percent": float(target),
                    "tie_break": tie_break,
                    "tick_size": float(tick),
                    "row_size_ticks": row_size_ticks,
                    "observation_basis": "BAR_HIGH_LOW_RANGE_ASSIGNED_TO_TIME_BRACKET",
                    "bar_timeframe_proxy": "INFERRED_FROM_BAR_OPEN_TO_NEXT_BAR_OPEN",
                    "last_bar_open_time": latest_bar["time"].isoformat(),
                    "available_at": latest_bar["available_at"].isoformat(),
                    "derived_at": cutoff.isoformat(),
                    "algorithm_version": TPO_SCHEMA_VERSION,
                })
    result = pd.DataFrame(records, columns=COLUMNS)
    if not result.empty:
        result = result.sort_values(
            ["session_start", "session_name", "bin_index"]
        ).reset_index(drop=True)
    return result
