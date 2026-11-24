"""Point-in-time session and anchored VWAP references.

Volume semantics are explicit and remain feed-specific. The module never
renames broker tick volume as exchange-traded volume.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
import hashlib
import numpy as np
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pandas as pd


VWAP_SCHEMA_VERSION = "vwap-reference/0.1.0"
VOLUME_TYPES = {
    "EXCHANGE_TRADE_VOLUME",
    "BROKER_TICK_VOLUME",
    "BROKER_REPORTED_VOLUME",
}


COLUMNS = [
    "reference_id", "instrument", "vwap_type", "session_name", "session_date",
    "anchor_id", "anchor_time", "session_start", "session_end", "timezone",
    "bar_open_time", "available_at", "derived_at", "price_basis", "volume_column",
    "volume_type", "volume_source", "volume_semantics_status",
    "bar_volume", "cumulative_volume", "vwap", "status",
    "algorithm_version",
]


def _validate_inputs(
    frame: pd.DataFrame,
    *,
    as_of: str,
    volume_column: str,
    volume_type: str,
    volume_source: str,
    price_basis: str,
) -> tuple[pd.DataFrame, pd.Timestamp]:
    if volume_type not in VOLUME_TYPES:
        raise ValueError("Volume type must be explicitly classified; UNKNOWN is not accepted")
    if not isinstance(volume_source, str) or not volume_source.strip():
        raise ValueError("volume_source is required")
    if price_basis not in {"close", "typical", "hl2", "ohlc4"}:
        raise ValueError("Unsupported VWAP price_basis")
    required = {"time", "high", "low", "close", volume_column}
    if price_basis == "ohlc4":
        required.add("open")
    if missing := sorted(required.difference(frame.columns)):
        raise ValueError(f"Missing VWAP input columns: {', '.join(missing)}")
    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("VWAP input timestamps must be valid and unique")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)
    numeric_columns = ["high", "low", "close", volume_column]
    if price_basis == "ohlc4":
        numeric_columns.append("open")
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    price_columns = ["high", "low", "close"] + (["open"] if price_basis == "ohlc4" else [])
    if data[price_columns].isna().any().any() or not np.isfinite(data[price_columns].to_numpy(dtype=float)).all():
        raise ValueError("VWAP OHLC prices must be finite and non-missing")
    if (data["high"] < data["low"]).any():
        raise ValueError("VWAP input contains high below low")
    if price_basis == "close":
        data["price"] = data["close"]
    elif price_basis == "typical":
        data["price"] = (data["high"] + data["low"] + data["close"]) / 3.0
    elif price_basis == "hl2":
        data["price"] = (data["high"] + data["low"]) / 2.0
    else:
        data["price"] = (data["open"] + data["high"] + data["low"] + data["close"]) / 4.0
    clock = pd.Timestamp(as_of)
    if pd.isna(clock):
        raise ValueError("Invalid VWAP as_of timestamp")
    clock = clock.tz_localize("UTC") if clock.tzinfo is None else clock.tz_convert("UTC")
    data = data.loc[data["available_at"].notna() & (data["available_at"] <= clock)].copy()
    if not data.empty:
        volume_values = data[volume_column].to_numpy(dtype=float)
        if (
            data[volume_column].isna().any()
            or not np.isfinite(volume_values).all()
            or (volume_values < 0).any()
        ):
            raise ValueError("Completed VWAP bars require finite, non-missing, non-negative volume")
    return data, clock


def _reference_id(identity: str) -> str:
    return "vwap_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]


def _series_records(
    group: pd.DataFrame,
    *,
    instrument: str,
    vwap_type: str,
    reference_id: str,
    volume_column: str,
    volume_type: str,
    volume_source: str,
    price_basis: str,
    derived_at: str,
    anchor_id: str | None = None,
    anchor_time: str | None = None,
    session_name: str | None = None,
    session_date: str | None = None,
    session_start: str | None = None,
    session_end: str | None = None,
    timezone_name: str | None = None,
) -> list[dict]:
    if group.empty:
        return []
    cumulative_volume = group[volume_column].cumsum()
    cumulative_price_volume = (group["price"] * group[volume_column]).cumsum()
    values = []
    for index, (_, row) in enumerate(group.iterrows()):
        total_volume = float(cumulative_volume.iloc[index])
        vwap = (
            float(cumulative_price_volume.iloc[index] / total_volume)
            if total_volume > 0 else None
        )
        values.append({
            "reference_id": reference_id,
            "instrument": instrument,
            "vwap_type": vwap_type,
            "session_name": session_name,
            "session_date": session_date,
            "anchor_id": anchor_id,
            "anchor_time": anchor_time,
            "session_start": session_start,
            "session_end": session_end,
            "timezone": timezone_name,
            "bar_open_time": row["time"].isoformat(),
            "available_at": row["available_at"].isoformat(),
            "derived_at": derived_at,
            "price_basis": price_basis,
            "volume_column": volume_column,
            "volume_type": volume_type,
            "volume_source": volume_source,
            "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED",
            "bar_volume": float(row[volume_column]),
            "cumulative_volume": total_volume,
            "vwap": vwap,
            "status": "AVAILABLE" if vwap is not None else "NO_CUMULATIVE_VOLUME",
            "algorithm_version": VWAP_SCHEMA_VERSION,
        })
    return values


def build_session_vwap(
    frame: pd.DataFrame,
    sessions: dict[str, dict[str, str]],
    *,
    instrument: str,
    as_of: str,
    volume_column: str = "tick_volume",
    volume_type: str,
    volume_source: str,
    price_basis: str = "typical",
) -> pd.DataFrame:
    """Build cumulative session VWAPs using explicit IANA session windows."""
    if not sessions:
        return pd.DataFrame(columns=COLUMNS)
    if not instrument.strip():
        raise ValueError("VWAP instrument is required")
    data, clock = _validate_inputs(
        frame, as_of=as_of, volume_column=volume_column,
        volume_type=volume_type, volume_source=volume_source,
        price_basis=price_basis,
    )
    records = []
    for name, definition in sessions.items():
        try:
            zone = ZoneInfo(definition["timezone"])
            start = time.fromisoformat(definition["start"])
            end = time.fromisoformat(definition["end"])
        except (KeyError, ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError(f"Invalid VWAP session definition for {name}: {exc}") from exc
        if data.empty:
            continue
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
        selected = data.copy()
        selected["_session_date"] = session_dates
        for session_date, group in selected.loc[selected["_session_date"].notna()].groupby("_session_date"):
            end_date = session_date + timedelta(days=1) if start > end else session_date
            naive_start = datetime.combine(session_date, start)
            naive_end = datetime.combine(end_date, end)
            try:
                start_local = pd.Timestamp(naive_start).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
                end_local = pd.Timestamp(naive_end).tz_localize(
                    zone, ambiguous="raise", nonexistent="raise"
                )
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Ambiguous/nonexistent VWAP session boundary for {name}: {exc}") from exc
            session_start = start_local.tz_convert("UTC").isoformat()
            session_end = end_local.tz_convert("UTC").isoformat()
            identity = f"{instrument}|SESSION|{name}|{session_date}|{volume_source}|{volume_type}|{price_basis}"
            ref_id = _reference_id(identity)
            records.extend(_series_records(
                group.sort_values("time"), instrument=instrument,
                vwap_type="SESSION", reference_id=ref_id,
                volume_column=volume_column, volume_type=volume_type,
                volume_source=volume_source, price_basis=price_basis,
                derived_at=clock.isoformat(),
                session_name=name, session_date=str(session_date),
                session_start=session_start, session_end=session_end,
                timezone_name=definition["timezone"],
            ))
    result = pd.DataFrame(records, columns=COLUMNS)
    if not result.empty:
        result = result.sort_values(["available_at", "session_name", "bar_open_time"]).reset_index(drop=True)
    return result


def build_anchored_vwap(
    frame: pd.DataFrame,
    *,
    instrument: str,
    as_of: str,
    anchor_time: str,
    anchor_id: str,
    volume_column: str = "tick_volume",
    volume_type: str,
    volume_source: str,
    price_basis: str = "typical",
) -> pd.DataFrame:
    """Build anchored VWAP from an explicit bar-open timestamp; no inferred anchors."""
    if not instrument.strip() or not isinstance(anchor_id, str) or not anchor_id.strip():
        raise ValueError("Anchored VWAP requires instrument and explicit anchor_id")
    data, clock = _validate_inputs(
        frame, as_of=as_of, volume_column=volume_column,
        volume_type=volume_type, volume_source=volume_source,
        price_basis=price_basis,
    )
    anchor = pd.Timestamp(anchor_time)
    if pd.isna(anchor):
        raise ValueError("Invalid VWAP anchor_time")
    anchor = anchor.tz_localize("UTC") if anchor.tzinfo is None else anchor.tz_convert("UTC")
    if anchor > clock:
        raise ValueError("VWAP anchor_time cannot be after as_of")
    all_times = pd.to_datetime(frame["time"], utc=True, errors="coerce")
    if not (all_times == anchor).any():
        raise ValueError("VWAP anchor_time must match an observed bar open exactly")
    group = data.loc[data["time"] >= anchor].sort_values("time")
    identity = f"{instrument}|ANCHORED|{anchor_id}|{anchor.isoformat()}|{volume_source}|{volume_type}|{price_basis}"
    ref_id = _reference_id(identity)
    records = _series_records(
        group, instrument=instrument, vwap_type="ANCHORED",
        reference_id=ref_id, volume_column=volume_column,
        volume_type=volume_type, volume_source=volume_source,
        price_basis=price_basis, derived_at=clock.isoformat(),
        anchor_id=anchor_id,
        anchor_time=anchor.isoformat(),
    )
    return pd.DataFrame(records, columns=COLUMNS)
