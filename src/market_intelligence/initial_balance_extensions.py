"""Causal Initial Balance extension measurements from completed post-IB OHLC bars.

This module reports range multiples reached beyond the IB high/low. It is a
descriptive extension tracker, not an acceptance/rejection or trade signal.
"""
from __future__ import annotations

import hashlib
import math
import pandas as pd

SCHEMA_VERSION = "ib-extension-ohlc/0.1.0"
NAMESPACE = "INITIAL_BALANCE_EXTENSION_OHLC"


def measure_ib_extensions(
    initial_balance: pd.DataFrame,
    bars: pd.DataFrame,
    *,
    as_of: str,
    multiples: tuple[float, ...] = (0.5, 1.0, 1.5, 2.0),
) -> pd.DataFrame:
    """Measure post-IB extensions per complete IB record using completed bars only."""
    required_ib = {"initial_balance_id", "instrument", "session_name", "session_date",
                   "status", "ib_high", "ib_low", "ib_range", "ib_end", "available_at"}
    required_bars = {"time", "high", "low"}
    if missing := sorted(required_ib.difference(initial_balance.columns)):
        raise ValueError(f"Missing Initial Balance fields: {', '.join(missing)}")
    if missing := sorted(required_bars.difference(bars.columns)):
        raise ValueError(f"Missing OHLC fields: {', '.join(missing)}")
    if not multiples or any(not math.isfinite(float(m)) or float(m) <= 0 for m in multiples):
        raise ValueError("multiples must contain finite positive values")
    if len(set(float(m) for m in multiples)) != len(multiples):
        raise ValueError("multiples must be unique")
    cutoff = pd.Timestamp(as_of)
    if pd.isna(cutoff):
        raise ValueError("Invalid as_of")
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any() or data["time"].duplicated().any():
        raise ValueError("OHLC timestamps must be valid and unique")
    data = data.sort_values("time").reset_index(drop=True)
    data["available_at"] = data["time"].shift(-1)
    for col in ("high", "low"):
        data[col] = pd.to_numeric(data[col], errors="coerce")
    completed = data.loc[data["available_at"].notna() & (data["available_at"] <= cutoff)].copy()
    vals = completed[["high", "low"]].to_numpy(dtype=float)
    if not all(math.isfinite(float(v)) for v in vals.flat) or (completed["high"] < completed["low"]).any():
        raise ValueError("Completed OHLC bars require finite valid high/low")
    records = []
    for ib in initial_balance.to_dict(orient="records"):
        if ib["status"] != "COMPLETE":
            continue
        high, low, width = float(ib["ib_high"]), float(ib["ib_low"]), float(ib["ib_range"])
        end = pd.Timestamp(ib["ib_end"])
        end = end.tz_localize("UTC") if end.tzinfo is None else end.tz_convert("UTC")
        session_bars = completed.loc[(completed["time"] >= end) & (completed["available_at"] <= cutoff)]
        if width <= 0 or not math.isfinite(width):
            raise ValueError("Complete Initial Balance requires finite positive range")
        observed_high = float(session_bars["high"].max()) if not session_bars.empty else None
        observed_low = float(session_bars["low"].min()) if not session_bars.empty else None
        for multiple in sorted(float(m) for m in multiples):
            up_level = high + width * multiple
            down_level = low - width * multiple
            reached_up = bool(observed_high is not None and observed_high >= up_level)
            reached_down = bool(observed_low is not None and observed_low <= down_level)
            identity = f"{ib['initial_balance_id']}|{multiple}|{SCHEMA_VERSION}"
            records.append({
                "extension_id": "ibe_" + hashlib.sha256(identity.encode()).hexdigest()[:24],
                "initial_balance_id": ib["initial_balance_id"], "instrument": ib["instrument"],
                "session_name": ib["session_name"], "session_date": ib["session_date"],
                "metric_namespace": NAMESPACE, "algorithm_version": SCHEMA_VERSION,
                "extension_multiple": multiple, "ib_range": width,
                "up_extension_level": up_level, "down_extension_level": down_level,
                "up_reached": reached_up, "down_reached": reached_down,
                "post_ib_observed_bar_count": len(session_bars),
                "post_ib_high": observed_high, "post_ib_low": observed_low,
                "available_at": (session_bars["available_at"].max().isoformat() if not session_bars.empty else cutoff.isoformat()),
                "derived_at": cutoff.isoformat(), "observation_basis": "COMPLETED_OHLC_RANGE",
            })
    return pd.DataFrame(records)
