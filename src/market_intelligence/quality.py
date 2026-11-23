"""Deterministic quality checks for normalized OHLC market data."""
from __future__ import annotations

from dataclasses import asdict, dataclass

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
    """Reject malformed bars; report suspicious but non-fatal market conditions."""
    import pandas as pd

    errors: list[str] = []
    warnings: list[str] = []
    missing = sorted(REQUIRED_COLUMNS.difference(frame.columns))
    if missing:
        return QualityReport(False, len(frame), (f"Missing columns: {', '.join(missing)}",), ())

    if frame.empty:
        return QualityReport(False, 0, ("No bars received",), ())

    times = pd.to_datetime(frame["time"], utc=True, errors="coerce")
    if times.isna().any():
        errors.append("Invalid or missing timestamps")
    elif times.duplicated().any():
        errors.append("Duplicate bar timestamps")
    elif not times.is_monotonic_increasing:
        errors.append("Bar timestamps are not ascending")

    numeric = ["open", "high", "low", "close", "tick_volume"]
    for column in numeric:
        values = pd.to_numeric(frame[column], errors="coerce")
        if values.isna().any():
            errors.append(f"Non-numeric or missing values in {column}")
    if not errors:
        high = frame["high"].astype(float)
        low = frame["low"].astype(float)
        open_ = frame["open"].astype(float)
        close = frame["close"].astype(float)
        volume = frame["tick_volume"].astype(float)
        if (high < low).any():
            errors.append("High is below low")
        if ((high < open_) | (high < close)).any():
            errors.append("High is below open or close")
        if ((low > open_) | (low > close)).any():
            errors.append("Low is above open or close")
        if (volume < 0).any():
            errors.append("Negative tick_volume")
        if (high == low).all():
            warnings.append("All bars have zero range")

    for column in ("symbol", "timeframe", "source"):
        if frame[column].isna().any() or frame[column].astype(str).str.strip().eq("").any():
            errors.append(f"Missing provenance field: {column}")
        elif frame[column].nunique(dropna=False) > 1:
            errors.append(f"Mixed {column} values in one batch")

    return QualityReport(not errors, len(frame), tuple(errors), tuple(warnings))
