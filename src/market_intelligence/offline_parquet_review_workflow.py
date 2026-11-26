"""Offline review workflow from locally persisted Parquet partitions."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json
import pandas as pd

from .settings import settings
from .integrated_market_context_pipeline import build_integrated_market_context, persist_integrated_market_context
from .conditional_scenario_candidates import build_conditional_scenario_candidates
from .context_review_bridge import review_context_scenario_bundle


def run_offline_parquet_review(*, symbol: str, timeframes: tuple[str,...]=("M15","H1","H4","D1"), as_of: str|None=None) -> dict:
    if not symbol or not timeframes: raise ValueError("symbol and timeframes required")
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    base=settings.market_data_dir/"ohlc"/symbol
    frames={}
    discovered={}
    for tf in timeframes:
        paths=sorted((base/tf).glob("date=*/bars.parquet"))
        if not paths: raise FileNotFoundError(f"No Parquet partitions for {symbol}/{tf}")
        parts=[pd.read_parquet(p) for p in paths]
        data=pd.concat(parts,ignore_index=True)
        data["time"]=pd.to_datetime(data["time"],utc=True,errors="coerce")
        data=data.loc[data["time"].notna() & (data["time"]<=cutoff)].sort_values("time").drop_duplicates("time").reset_index(drop=True)
        if data.empty: raise ValueError(f"No bars visible by cutoff for {symbol}/{tf}")
        frames[tf]=data
        discovered[tf]={"partition_count":len(paths),"row_count":len(data),"first":data["time"].iloc[0].isoformat(),"last":data["time"].iloc[-1].isoformat()}
    context=build_integrated_market_context(frames,instrument=symbol,source="LOCAL_PARQUET",as_of=cutoff)
    context_path=persist_integrated_market_context(context,settings.data_dir/"offline_context"/symbol)
    scenarios=build_conditional_scenario_candidates(context,as_of=cutoff)
    root=settings.data_dir/"offline_scenarios"/symbol;root.mkdir(parents=True,exist_ok=True)
    scen_path=root/(scenarios["bundle_hash"]+".json")
    if not scen_path.exists():
        tmp=scen_path.with_suffix(".json.tmp");tmp.write_text(json.dumps(scenarios,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8");tmp.replace(scen_path)
    review=review_context_scenario_bundle(context,scenarios,as_of=cutoff,output_dir=settings.data_dir/"offline_review_reports"/symbol)
    return {"schema_version":"offline-parquet-review/0.1.0","instrument":symbol,"as_of":cutoff,"parquet_inventory":discovered,"context_hash":context["bundle_hash"],"context_snapshot":str(context_path),"scenario_hash":scenarios["bundle_hash"],"scenario_snapshot":str(scen_path),"review_status":review.get("status"),"review_hash":review.get("report_hash"),"review_blockers":review.get("blockers"),"execution_authorized":False,"live_trading_enabled":False,"limitations":["Reads existing local Parquet only; no MT5 connection or network activity.","Review is not a forecast, trading signal or profitability validation."]}
