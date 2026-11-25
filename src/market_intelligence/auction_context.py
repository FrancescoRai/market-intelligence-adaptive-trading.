"""Deterministic auction/value context assembly from available profile observations.

This module summarizes descriptive value references; it does not infer trading signals.
"""
from __future__ import annotations
import pandas as pd

SCHEMA_VERSION = "auction-context/0.1.0"


def build_auction_context(profile_bins: pd.DataFrame, value_migration: pd.DataFrame,
                          *, instrument: str, as_of: str, current_price: float | None = None) -> dict:
    cutoff = pd.Timestamp(as_of)
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    bins = profile_bins.copy() if profile_bins is not None else pd.DataFrame()
    migrations = value_migration.copy() if value_migration is not None else pd.DataFrame()
    if not bins.empty:
        if "available_at" not in bins: raise ValueError("Profile context requires available_at")
        bins["available_at"] = pd.to_datetime(bins["available_at"], utc=True, errors="coerce")
        if bins["available_at"].isna().any(): raise ValueError("Invalid profile available_at")
        bins = bins.loc[bins["available_at"] <= cutoff]
    if not migrations.empty:
        if "available_at" not in migrations: raise ValueError("Migration context requires available_at")
        migrations["available_at"] = pd.to_datetime(migrations["available_at"], utc=True, errors="coerce")
        if migrations["available_at"].isna().any(): raise ValueError("Invalid migration available_at")
        migrations = migrations.loc[migrations["available_at"] <= cutoff]
    result = {"schema_version": SCHEMA_VERSION, "instrument": instrument, "as_of": cutoff.isoformat(),
              "current_price": current_price, "profiles": [], "value_migration": [],
              "status": "INSUFFICIENT_DATA", "limitations": [
              "Profile inputs may be OHLC-derived proxies and must retain their metric namespace.",
              "This context is descriptive and does not infer acceptance, rejection, direction, or trade signals."]}
    if not bins.empty:
        for pid, group in bins.groupby("profile_id"):
            group = group.sort_values("price_center")
            poc = group.loc[group["is_poc"]]
            va = group.loc[group["in_value_area"]]
            if poc.empty or va.empty: continue
            low, high = float(va["price_low"].min()), float(va["price_high"].max())
            p = {"profile_id": str(pid), "session_name": str(group["session_name"].iloc[0]),
                 "session_date": str(group["session_date"].iloc[0]),
                 "metric_namespace": str(group["metric_namespace"].iloc[0]),
                 "poc": float(poc["price_center"].iloc[0]), "value_low": low, "value_high": high,
                 "available_at": group["available_at"].max().isoformat()}
            if current_price is not None:
                p["price_location_vs_value"] = "ABOVE_VALUE" if current_price > high else "BELOW_VALUE" if current_price < low else "WITHIN_VALUE"
            result["profiles"].append(p)
    if not migrations.empty:
        cols = ["migration_id", "metric_namespace", "session_name", "previous_profile_id",
                "current_profile_id", "poc_delta", "poc_migration", "value_area_low_delta",
                "value_area_high_delta", "value_area_overlap_ratio", "available_at"]
        selected = migrations[[c for c in cols if c in migrations.columns]].copy()
        if "available_at" in selected.columns:
            selected["available_at"] = selected["available_at"].map(lambda x: x.isoformat() if hasattr(x, "isoformat") else str(x))
        selected = selected.astype(object).where(pd.notna(selected), None)
        result["value_migration"] = selected.to_dict("records")
    result["status"] = "AVAILABLE" if result["profiles"] or result["value_migration"] else "INSUFFICIENT_DATA"
    return result
