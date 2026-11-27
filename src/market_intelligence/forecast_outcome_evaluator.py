"""Evaluate frozen forecast threshold definitions against locally archived OHLC.

Read-only evaluator: outcomes are suggestions until explicitly persisted. Uses
next-observed-bar time as conservative closed-bar availability proof.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path
import pandas as pd
from .forecast_ledger import list_forecasts, load_outcomes
from .settings import settings
from .mt5_adapter import _safe_symbol

OPS = {"gt": lambda a,b: a>b, "gte": lambda a,b: a>=b, "lt": lambda a,b: a<b, "lte": lambda a,b: a<=b, "eq": lambda a,b: a==b}

def _utc(v):
    dt = datetime.fromisoformat(str(v).replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def _load_bars(symbol, timeframe):
    root=settings.market_data_dir / "ohlc" / _safe_symbol(symbol) / timeframe
    paths=sorted(root.glob("date=*/bars.parquet"))
    if not paths: return pd.DataFrame()
    frame=pd.concat([pd.read_parquet(p) for p in paths],ignore_index=True)
    if "time" not in frame or "close" not in frame: raise ValueError("bars must include time and close")
    frame["time"]=pd.to_datetime(frame["time"],utc=True,errors="coerce")
    frame=frame.dropna(subset=["time","close"]).sort_values("time").drop_duplicates("time").reset_index(drop=True)
    frame["available_at"]=frame["time"].shift(-1)
    return frame

def evaluate_forecast_thresholds(*, symbol:str, as_of:str|None=None, ledger_root=None):
    cutoff=_utc(as_of or datetime.now(timezone.utc).isoformat())
    root=Path(ledger_root) if ledger_root is not None else settings.data_dir / "forecast_ledger"
    forecasts=list_forecasts(root)
    evaluated=[]; pending=[]; skipped=[]
    cache={}
    for f in forecasts:
        if f.get("instrument","").upper()!=symbol.upper() or f.get("record_type")!="FORECAST":
            continue
        # Point-in-time eligibility: a forecast created after the evaluation cutoff is invisible.
        if _utc(f.get("issued_at", f.get("information_cutoff"))) > cutoff:
            skipped.append({"forecast_id":f["forecast_id"],"status":"FORECAST_NOT_VISIBLE_AT_CUTOFF"})
            continue
        if _utc(f["horizon_end_at"])>cutoff:
            pending.append({"forecast_id":f["forecast_id"],"horizon_end_at":f["horizon_end_at"],"status":"HORIZON_NOT_ENDED"})
            continue
        if load_outcomes(root,f["forecast_id"]):
            skipped.append({"forecast_id":f["forecast_id"],"status":"OUTCOME_ALREADY_RECORDED"})
            continue
        tf=f["evaluation"]["timeframe"]
        key=(symbol,tf)
        if key not in cache: cache[key]=_load_bars(symbol,tf)
        bars=cache[key]
        if bars.empty:
            pending.append({"forecast_id":f["forecast_id"],"status":"NO_LOCAL_BARS"})
            continue
        start,end=_utc(f["horizon_start_at"]),_utc(f["horizon_end_at"])
        eligible=bars.loc[(bars["available_at"].notna()) & (bars["available_at"]<=cutoff) & (bars["time"]>=pd.Timestamp(start)) & (bars["available_at"]<=pd.Timestamp(end))]
        if eligible.empty:
            pending.append({"forecast_id":f["forecast_id"],"status":"NO_ELIGIBLE_CLOSED_BAR"})
            continue
        row=eligible.iloc[-1]
        close=float(row["close"]); rule=f["evaluation"]; threshold=float(rule["threshold"])
        met=OPS[rule["operator"]](close,threshold)
        observed=row["available_at"].isoformat()
        result={"evaluation":rule,"observed_close":close,"threshold_condition_met":bool(met),"bar_time":row["time"].isoformat(),"bar_available_at":observed,"policy":"last_closed_bar_available_by_horizon_end"}
        outcome_status="CONDITION_MET" if met else "CONDITION_NOT_MET"
        outcome_id="oc_"+hashlib.sha256((f["forecast_id"]+"|"+observed+"|"+json.dumps(rule,sort_keys=True)).encode()).hexdigest()[:32]
        evaluated.append({"forecast_id":f["forecast_id"],"outcome_id":outcome_id,"outcome_status":outcome_status,"observed_at":observed,"evaluated_at":cutoff.isoformat(),"result":result,"evidence_refs":[{"evidence_id":"bar_"+hashlib.sha256((symbol+"|"+tf+"|"+observed).encode()).hexdigest()[:32],"available_at":observed}]})
    return {"schema_version":"forecast-threshold-review/0.1.0","instrument":symbol,"as_of":cutoff.isoformat(),"evaluated_candidates":evaluated,"pending":pending,"skipped":skipped,"status":"REVIEW_ONLY_NOT_PERSISTED","limitations":["Evaluation uses a frozen single threshold condition, not forecast profitability.","Last observed closed-bar availability is inferred using the next bar timestamp.","Candidate outcomes are not persisted automatically; inspect and explicitly record them."],"execution_authorized":False}
