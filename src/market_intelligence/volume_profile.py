"""Session price-distribution profiles from completed OHLC bars.

This is deliberately a BAR VOLUME PROXY, not trade-level Volume-at-Price and
not Market Profile/TPO. Each completed bar's declared volume is assigned to
one configured representative price. The output preserves that limitation.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
import hashlib
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import numpy as np
import pandas as pd


PROFILE_SCHEMA_VERSION = "bar-price-profile/0.1.0"
PROFILE_NAMESPACE = "BAR_VOLUME_PROXY_AT_PRICE"

COLUMNS = [
    "profile_id", "instrument", "source", "detector_version", "metric_namespace", "session_name",
    "session_date", "timezone", "session_start", "session_end",
    "bin_index", "price_low", "price_high", "price_center",
    "activity", "activity_share", "is_poc", "in_value_area",
    "poc_price", "vah_price", "val_price", "value_area_percent",
    "tie_break", "tick_size", "row_size_ticks", "price_basis",
    "volume_column", "volume_type", "volume_source",
    "volume_semantics_status", "observation_basis",
    "last_bar_open_time", "available_at", "derived_at",
    "algorithm_version",
]


def _utc_timestamp(value: str, field: str) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if pd.isna(stamp):
        raise ValueError(f"Invalid {field}")
    return stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")


def _price_for_row(row: pd.Series, basis: str) -> float:
    if basis == "close":
        return float(row["close"])
    if basis == "typical":
        return float((row["high"] + row["low"] + row["close"]) / 3.0)
    if basis == "hl2":
        return float((row["high"] + row["low"]) / 2.0)
    raise ValueError("Unsupported profile price_basis")


def _value_area(
    volumes: dict[int, Decimal],
    poc_index: int,
    target: Decimal,
    tie_break: str,
) -> tuple[int, int]:
    low = high = poc_index
    accumulated = volumes[poc_index]
    total = sum(volumes.values(), Decimal("0"))
    while accumulated < total * target and (low > min(volumes) or high < max(volumes)):
        lower_volume = volumes.get(low - 1, Decimal("0")) if low > min(volumes) else Decimal("-1")
        upper_volume = volumes.get(high + 1, Decimal("0")) if high < max(volumes) else Decimal("-1")
        if lower_volume > upper_volume:
            low -= 1
            accumulated += lower_volume
        elif upper_volume > lower_volume:
            high += 1
            accumulated += upper_volume
        elif tie_break == "LOWEST_PRICE" and low > min(volumes):
            low -= 1
            accumulated += lower_volume
        elif high < max(volumes):
            high += 1
            accumulated += upper_volume
        else:
            low -= 1
            accumulated += lower_volume
    return low, high


def build_session_bar_volume_profile(
    frame: pd.DataFrame,
    sessions: dict[str, dict[str, str]],
    *,
    instrument: str,
    as_of: str,
    tick_size: float,
    row_size_ticks: int = 1,
    volume_column: str = "tick_volume",
    volume_type: str,
    volume_source: str,
    price_basis: str = "typical",
    value_area_percent: float = 0.70,
    tie_break: str = "LOWEST_PRICE",
) -> pd.DataFrame:
    """Build explicit-session profiles by assigning each completed bar to one price bin.

    The result is always BAR_VOLUME_PROXY_AT_PRICE. It must not be relabelled
    exchange Volume-at-Price or TPO/Market Profile, even if volume_type is
    declared as exchange volume: OHLC bars do not reveal intrabar distribution.
    """
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("Profile instrument is required")
    if not isinstance(volume_source, str) or not volume_source.strip():
        raise ValueError("Profile volume_source is required")
    if volume_type not in {"EXCHANGE_TRADE_VOLUME", "BROKER_TICK_VOLUME", "BROKER_REPORTED_VOLUME"}:
        raise ValueError("Profile volume_type must be explicitly classified")
    if price_basis not in {"close", "typical", "hl2"}:
        raise ValueError("Unsupported profile price_basis")
    if tie_break not in {"LOWEST_PRICE", "HIGHEST_PRICE"}:
        raise ValueError("tie_break must be LOWEST_PRICE or HIGHEST_PRICE")
    if isinstance(row_size_ticks, bool) or not isinstance(row_size_ticks, int) or row_size_ticks < 1:
        raise ValueError("row_size_ticks must be a positive integer")
    try:
        tick = Decimal(str(tick_size))
        target = Decimal(str(value_area_percent))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid tick_size or value_area_percent") from exc
    if not tick.is_finite() or tick <= 0:
        raise ValueError("tick_size must be finite and positive")
    if not target.is_finite() or not Decimal("0") < target <= Decimal("1"):
        raise ValueError("value_area_percent must be in (0, 1]")
    if not sessions:
        return pd.DataFrame(columns=COLUMNS)

    required = {"time", "high", "low", "close", volume_column}
    if price_basis == "typical":
        required.update({"high", "low", "close"})
    if missing := sorted(required.difference(frame.columns)):
        raise ValueError(f"Missing profile input columns: {', '.join(missing)}")
    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("Profile timestamps must be valid and unique")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)
    cutoff = _utc_timestamp(as_of, "profile as_of")
    data = data.loc[data["available_at"].notna() & (data["available_at"] <= cutoff)].copy()
    for column in ("high", "low", "close", volume_column):
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if not data.empty:
        numeric = data[["high", "low", "close", volume_column]].to_numpy(dtype=float)
        if not np.isfinite(numeric).all() or (data[volume_column] < 0).any():
            raise ValueError("Completed profile bars require finite OHLC and non-negative volume")
        if (data["high"] < data["low"]).any():
            raise ValueError("Profile input contains high below low")

    records: list[dict] = []
    bin_width = tick * row_size_ticks
    for session_name, definition in sessions.items():
        try:
            zone = ZoneInfo(definition["timezone"])
            start = time.fromisoformat(definition["start"])
            end = time.fromisoformat(definition["end"])
            if start == end:
                raise ValueError("Session start and end must differ")
        except (KeyError, ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError(f"Invalid profile session definition for {session_name}: {exc}") from exc
        if data.empty:
            continue
        local = data["time"].dt.tz_convert(zone)
        session_dates = []
        for stamp in local:
            local_time = stamp.time().replace(tzinfo=None)
            overnight = start > end
            inside = (local_time >= start or local_time < end) if overnight else start <= local_time < end
            if not inside:
                session_dates.append(None)
            elif overnight and local_time < end:
                session_dates.append(stamp.date() - timedelta(days=1))
            else:
                session_dates.append(stamp.date())
        selected = data.copy()
        selected["_session_date"] = session_dates
        for session_date, group in selected.loc[selected["_session_date"].notna()].groupby("_session_date"):
            end_date = session_date + timedelta(days=1) if start > end else session_date
            try:
                start_local = pd.Timestamp(datetime.combine(session_date, start)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
                end_local = pd.Timestamp(datetime.combine(end_date, end)).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Ambiguous/nonexistent profile session boundary for {session_name}: {exc}") from exc
            session_start = start_local.tz_convert("UTC").isoformat()
            session_end = end_local.tz_convert("UTC").isoformat()
            volumes: dict[int, Decimal] = {}
            for _, row in group.iterrows():
                price = Decimal(str(_price_for_row(row, price_basis)))
                index = int((price / bin_width).to_integral_value(rounding=ROUND_FLOOR))
                amount = Decimal(str(row[volume_column]))
                volumes[index] = volumes.get(index, Decimal("0")) + amount
            if not volumes or sum(volumes.values(), Decimal("0")) <= 0:
                continue
            for index in range(min(volumes), max(volumes) + 1):
                volumes.setdefault(index, Decimal("0"))
            max_volume = max(volumes.values())
            poc_candidates = [index for index, value in volumes.items() if value == max_volume]
            poc_index = min(poc_candidates) if tie_break == "LOWEST_PRICE" else max(poc_candidates)
            va_low, va_high = _value_area(volumes, poc_index, target, tie_break)
            total = sum(volumes.values(), Decimal("0"))
            def center(index: int) -> float:
                return float((Decimal(index) + Decimal("0.5")) * bin_width)
            identity = (
                f"{instrument}|{session_name}|{session_date}|{volume_source}|{volume_type}|"
                f"{price_basis}|{tick}|{row_size_ticks}|{target}|{tie_break}|"
                f"{definition['timezone']}|{session_start}|{session_end}|{PROFILE_SCHEMA_VERSION}"
            )
            profile_id = "barprof_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
            last = group.sort_values("time").iloc[-1]
            for index in sorted(volumes):
                amount = volumes[index]
                records.append({
                    "profile_id": profile_id,
                    "instrument": instrument,
                    "source": volume_source,
                    "detector_version": PROFILE_SCHEMA_VERSION,
                    "metric_namespace": PROFILE_NAMESPACE,
                    "session_name": session_name,
                    "session_date": str(session_date),
                    "timezone": definition["timezone"],
                    "session_start": session_start,
                    "session_end": session_end,
                    "bin_index": index,
                    "price_low": float(Decimal(index) * bin_width),
                    "price_high": float((Decimal(index) + Decimal("1")) * bin_width),
                    "price_center": center(index),
                    "activity": float(amount),
                    "activity_share": float(amount / total),
                    "is_poc": index == poc_index,
                    "in_value_area": va_low <= index <= va_high,
                    "poc_price": center(poc_index),
                    "vah_price": center(va_high),
                    "val_price": center(va_low),
                    "value_area_percent": float(target),
                    "tie_break": tie_break,
                    "tick_size": float(tick),
                    "row_size_ticks": row_size_ticks,
                    "price_basis": price_basis,
                    "volume_column": volume_column,
                    "volume_type": volume_type,
                    "volume_source": volume_source,
                    "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED",
                    "observation_basis": "COMPLETED_BAR_VOLUME_ASSIGNED_TO_SINGLE_PRICE",
                    "last_bar_open_time": last["time"].isoformat(),
                    "available_at": last["available_at"].isoformat(),
                    "derived_at": cutoff.isoformat(),
                    "algorithm_version": PROFILE_SCHEMA_VERSION,
                })
    result = pd.DataFrame(records, columns=COLUMNS)
    if not result.empty:
        result = result.sort_values(
            ["session_start", "session_name", "bin_index"]
        ).reset_index(drop=True)
    return result
