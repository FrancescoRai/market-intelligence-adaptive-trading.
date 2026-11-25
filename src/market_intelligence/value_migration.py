"""Descriptive, causal session-to-session value migration from profile bins."""
from __future__ import annotations
import hashlib
import math
import pandas as pd

SCHEMA_VERSION = "value-migration/0.1.0"


def measure_value_migration(profile_bins: pd.DataFrame, *, as_of: str) -> pd.DataFrame:
    required = {"profile_id", "instrument", "session_name", "session_date", "metric_namespace", "price_low", "price_high", "price_center", "in_value_area", "is_poc", "available_at"}
    if missing := sorted(required.difference(profile_bins.columns)):
        raise ValueError(f"Missing profile fields: {', '.join(missing)}")
    cutoff = pd.Timestamp(as_of)
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    data = profile_bins.copy()
    data["available_at"] = pd.to_datetime(data["available_at"], utc=True, errors="coerce")
    if data["available_at"].isna().any(): raise ValueError("Invalid profile available_at")
    data = data.loc[data["available_at"] <= cutoff]
    outputs=[]
    for (instrument, session_name, namespace), group in data.groupby(["instrument","session_name","metric_namespace"]):
        profiles=[]
        for pid, bins in group.groupby("profile_id"):
            bins=bins.sort_values("price_center")
            if bins.empty: continue
            poc=bins.loc[bins["is_poc"]]
            va=bins.loc[bins["in_value_area"]]
            if poc.empty or va.empty: continue
            profiles.append({"profile_id":pid,"session_date":str(bins["session_date"].iloc[0]),"available_at":bins["available_at"].max(),"poc":float(poc["price_center"].iloc[0]),"val":float(va["price_low"].min()),"vah":float(va["price_high"].max()),"low":float(bins["price_low"].min()),"high":float(bins["price_high"].max())})
        profiles.sort(key=lambda p:(p["available_at"],p["session_date"],p["profile_id"]))
        for prev,current in zip(profiles,profiles[1:]):
            width=max(prev["vah"]-prev["val"],current["vah"]-current["val"])
            overlap=max(0.0,min(prev["vah"],current["vah"])-max(prev["val"],current["val"]))
            overlap_ratio=overlap/width if width>0 else None
            delta=current["poc"]-prev["poc"]
            identity=f"{instrument}|{session_name}|{namespace}|{prev['profile_id']}|{current['profile_id']}|{SCHEMA_VERSION}"
            outputs.append({"migration_id":"vm_"+hashlib.sha256(identity.encode()).hexdigest()[:24],"instrument":instrument,"session_name":session_name,"metric_namespace":namespace,"previous_profile_id":prev["profile_id"],"current_profile_id":current["profile_id"],"previous_session_date":prev["session_date"],"current_session_date":current["session_date"],"previous_poc":prev["poc"],"current_poc":current["poc"],"poc_delta":delta,"poc_migration":"UP" if delta>0 else "DOWN" if delta<0 else "UNCHANGED","previous_val":prev["val"],"previous_vah":prev["vah"],"current_val":current["val"],"current_vah":current["vah"],"value_area_low_delta":current["val"]-prev["val"],"value_area_high_delta":current["vah"]-prev["vah"],"value_area_overlap_ratio":overlap_ratio,"previous_profile_low":prev["low"],"previous_profile_high":prev["high"],"current_profile_low":current["low"],"current_profile_high":current["high"],"available_at":current["available_at"].isoformat(),"derived_at":cutoff.isoformat(),"schema_version":SCHEMA_VERSION,"interpretation":"DESCRIPTIVE_VALUE_MIGRATION_NOT_ACCEPTANCE_OR_DIRECTION_SIGNAL"})
    return pd.DataFrame(outputs)
