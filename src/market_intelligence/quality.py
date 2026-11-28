"""Deterministic fail-closed quality checks for normalized OHLC market data."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math

REQUIRED_COLUMNS = {"time", "open", "high", "low", "close", "tick_volume", "symbol", "timeframe", "source"}


@dataclass(frozen=True)
class QualityReport:
    accepted: bool
    rows: int
    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict:
        return asdict(self)


def validate_ohlc(frame) -> QualityReport:
    """Validate one homogeneous OHLC batch; malformed/non-finite values fail closed."""
    import pandas as pd

    errors: list[str] = []
    warnings: list[str] = []
    if not hasattr(frame, "columns") or not hasattr(frame, "empty"):
        return QualityReport(False, 0, ("Input must be a tabular dataframe",), ())
    missing = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing:
        return QualityReport(False, len(frame), (f"Missing columns: {', '.join(missing)}",), ())
    if frame.empty:
        return QualityReport(False, 0, ("No bars received",), ())

    naive_timestamp_indices = []
    invalid_timestamp_indices = []
    for index, value in enumerate(frame["time"].tolist()):
        try:
            stamp = pd.Timestamp(value)
        except (TypeError, ValueError, OverflowError):
            invalid_timestamp_indices.append(index)
            continue
        if pd.isna(stamp):
            invalid_timestamp_indices.append(index)
        elif stamp.tzinfo is None or stamp.utcoffset() is None:
            naive_timestamp_indices.append(index)
    if invalid_timestamp_indices:
        errors.append("Invalid or missing timestamps")
    if naive_timestamp_indices:
        errors.append("Timezone missing in timestamps")
    times = pd.to_datetime(frame["time"], utc=True, errors="coerce")
    if not invalid_timestamp_indices and not naive_timestamp_indices and times.duplicated().any():
        errors.append("Duplicate bar timestamps")
    elif not times.is_monotonic_increasing:
        errors.append("Bar timestamps are not ascending")

    converted = {}
    for column in ("open", "high", "low", "close", "tick_volume"):
        values = pd.to_numeric(frame[column], errors="coerce")
        if values.isna().any():
            errors.append(f"Non-numeric or missing values in {column}")
        elif not values.map(lambda x: math.isfinite(float(x))).all():
            errors.append(f"Non-finite values in {column}")
        else:
            converted[column] = values.astype(float)

    if len(converted) == 5:
        high, low = converted["high"], converted["low"]
        open_, close, volume = converted["open"], converted["close"], converted["tick_volume"]
        if (high < low).any(): errors.append("High is below low")
        if ((high < open_) | (high < close)).any(): errors.append("High is below open or close")
        if ((low > open_) | (low > close)).any(): errors.append("Low is above open or close")
        if (volume < 0).any(): errors.append("Negative tick_volume")
        if (high == low).any(): warnings.append("One or more bars have zero range")

    for column in ("symbol", "timeframe", "source"):
        if frame[column].isna().any() or frame[column].astype(str).str.strip().eq("").any():
            errors.append(f"Missing provenance field: {column}")
        elif frame[column].nunique(dropna=False) > 1:
            errors.append(f"Mixed {column} values in one batch")

    return QualityReport(not errors, len(frame), tuple(errors), tuple(warnings))

TIMEFRAME_SECONDS = {
    "M1":60,"M2":120,"M3":180,"M4":240,"M5":300,"M6":360,"M10":600,
    "M12":720,"M15":900,"M20":1200,"M30":1800,"H1":3600,"H2":7200,
    "H3":10800,"H4":14400,"H6":21600,"H8":28800,"H12":43200,
    "D1":86400,"W1":604800,"MN1":2592000,
}

@dataclass(frozen=True)
class ContinuityReport:
    timeframe: str
    expected_seconds: int | None
    rows: int
    missing_intervals: int
    largest_gap_seconds: int
    gap_pairs: tuple[dict, ...]
    warnings: tuple[str, ...]

    def to_dict(self) -> dict:
        return asdict(self)

def inspect_bar_continuity(frame, *, timeframe, max_gap_pairs=100):
    """Report time gaps without assuming exchange calendars or synthesizing bars.

    Weekend/session gaps are intentionally reported as gaps, not labeled corruption.
    """
    import pandas as pd
    tf = str(timeframe).strip().upper()
    seconds = TIMEFRAME_SECONDS.get(tf)
    if seconds is None:
        raise ValueError(f"unsupported timeframe: {tf}")
    if max_gap_pairs < 0:
        raise ValueError("max_gap_pairs must be non-negative")
    if not hasattr(frame, "columns") or "time" not in frame.columns:
        raise ValueError("frame requires time column")
    if frame.empty:
        return ContinuityReport(tf,seconds,0,0,0,(),("No bars to inspect",))
    for value in frame["time"].tolist():
        try:
            stamp=pd.Timestamp(value)
        except (TypeError,ValueError,OverflowError) as exc:
            raise ValueError("continuity inspection requires valid timestamps") from exc
        if pd.isna(stamp):
            raise ValueError("continuity inspection requires valid timestamps")
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("continuity inspection requires timezone-aware timestamps")
    times=pd.to_datetime(frame["time"],utc=True,errors="coerce")
    if times.isna().any(): raise ValueError("continuity inspection requires valid timestamps")
    if times.duplicated().any(): raise ValueError("continuity inspection requires unique timestamps")
    if not times.is_monotonic_increasing: raise ValueError("continuity inspection requires ascending timestamps")
    diffs=times.diff().dropna()
    gaps=diffs[diffs>pd.Timedelta(seconds=seconds)]
    pairs=[]
    for idx, delta in gaps.head(max_gap_pairs).items():
        pairs.append({"previous_time":times.iloc[idx-1].isoformat(),"next_time":times.iloc[idx].isoformat(),"gap_seconds":int(delta.total_seconds()),"missing_intervals_estimate":max(0,int(round(delta.total_seconds()/seconds))-1)})
    missing=sum(max(0,int(round(float(delta.total_seconds())/seconds))-1) for delta in gaps)
    warnings=("Gaps may represent sessions, weekends, holidays, feed outages or missing bars; calendar-aware classification is not performed.",) if len(gaps) else ()
    return ContinuityReport(tf,seconds,len(frame),missing,int(gaps.max().total_seconds()) if len(gaps) else 0,tuple(pairs),warnings)
