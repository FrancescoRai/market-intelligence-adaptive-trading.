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
