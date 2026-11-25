"""Dataset integrity and coverage diagnostics for normalized OHLC datasets.

This module deliberately reports gaps without labeling them as missing market bars:
session closures and instrument calendars require calendar-aware classification.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import timedelta
from typing import Any


TIMEFRAME_MINUTES = {
    "M1": 1, "M2": 2, "M3": 3, "M4": 4, "M5": 5, "M6": 6,
    "M10": 10, "M12": 12, "M15": 15, "M20": 20, "M30": 30,
    "H1": 60, "H2": 120, "H3": 180, "H4": 240, "H6": 360,
    "H8": 480, "H12": 720, "D1": 1440,
}


@dataclass(frozen=True)
class DatasetIntegrityReport:
    accepted: bool
    rows: int
    timeframe: str
    first_timestamp: str | None
    last_timestamp: str | None
    gap_count: int
    gaps: tuple[dict[str, Any], ...]
    freshness_seconds: float | None
    stale: bool | None
    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def inspect_dataset(frame, timeframe: str, *, now=None, max_age_seconds: float | None = None,
                   gap_multiplier: float = 1.5) -> DatasetIntegrityReport:
    """Check chronology, coverage gaps and optional freshness without calendar assumptions."""
    import pandas as pd

    errors: list[str] = []
    warnings: list[str] = []
    gaps: list[dict[str, Any]] = []
    tf = str(timeframe).upper()
    if tf not in TIMEFRAME_MINUTES:
        errors.append(f"Unsupported timeframe for gap analysis: {tf}")
    if not hasattr(frame, "columns") or "time" not in getattr(frame, "columns", []):
        errors.append("Input must be a dataframe with time column")
        return DatasetIntegrityReport(False, 0, tf, None, None, 0, (), None, None,
                                     tuple(errors), tuple(warnings))
    if frame.empty:
        errors.append("Empty dataset")
        return DatasetIntegrityReport(False, 0, tf, None, None, 0, (), None, None,
                                     tuple(errors), tuple(warnings))
    times = pd.to_datetime(frame["time"], utc=True, errors="coerce")
    if times.isna().any():
        errors.append("Invalid timestamps")
    elif times.duplicated().any():
        errors.append("Duplicate timestamps")
    elif not times.is_monotonic_increasing:
        errors.append("Timestamps not ascending")

    first = None if times.isna().any() else times.iloc[0].isoformat()
    last = None if times.isna().any() else times.iloc[-1].isoformat()
    if not errors and tf in TIMEFRAME_MINUTES:
        expected = timedelta(minutes=TIMEFRAME_MINUTES[tf])
        threshold = expected.total_seconds() * float(gap_multiplier)
        for prev, nxt in zip(times.iloc[:-1], times.iloc[1:]):
            delta = (nxt - prev).total_seconds()
            if delta > threshold:
                gaps.append({"from": prev.isoformat(), "to": nxt.isoformat(),
                             "duration_seconds": delta, "expected_seconds": expected.total_seconds()})
        if gaps:
            warnings.append("Coverage gaps detected; calendar/session classification is not applied")

    freshness = stale = None
    if now is not None and last is not None:
        now_ts = pd.Timestamp(now)
        if now_ts.tzinfo is None:
            errors.append("Freshness reference time must be timezone-aware")
        else:
            freshness = max(0.0, (now_ts.tz_convert("UTC") - pd.Timestamp(last)).total_seconds())
            if max_age_seconds is not None:
                stale = freshness > float(max_age_seconds)
                if stale:
                    warnings.append("Dataset is stale against configured maximum age")
    elif max_age_seconds is not None:
        warnings.append("Freshness not evaluated: reference time not supplied")

    return DatasetIntegrityReport(not errors, len(frame), tf, first, last, len(gaps),
                                 tuple(gaps), freshness, stale, tuple(errors), tuple(warnings))
