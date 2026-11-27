"""Filesystem-only readiness inspection for local multi-symbol shadow batches."""
from __future__ import annotations
from pathlib import Path

def inspect_batch_data(*, symbols, timeframes, market_data_root):
    if not isinstance(symbols,(list,tuple)) or not symbols or any(not isinstance(s,str) or not s.strip() for s in symbols):
        raise ValueError("symbols must be a non-empty sequence")
    if not isinstance(timeframes,(list,tuple)) or not timeframes or any(not isinstance(t,str) or not t.strip() for t in timeframes):
        raise ValueError("timeframes must be a non-empty sequence")
    root=Path(market_data_root)
    rows=[]
    for symbol in symbols:
        safe="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in symbol)
        checks=[]
        for tf in timeframes:
            folder=root/safe/tf
            partitions=sorted(folder.glob("date=*/bars.parquet")) if folder.exists() else []
            checks.append({"timeframe":tf,"partition_count":len(partitions),"partition_files":[p.as_posix() for p in partitions],"status":"AVAILABLE" if partitions else "MISSING"})
        missing=[x["timeframe"] for x in checks if x["status"]=="MISSING"]
        rows.append({"symbol":symbol,"status":"READY" if not missing else "INCOMPLETE","missing_timeframes":missing,"timeframes":checks})
    ready=sum(r["status"]=="READY" for r in rows)
    return {"schema_version":"batch-data-preflight/0.1.0","market_data_root":str(root),"requested_symbols":len(rows),"ready_symbols":ready,"incomplete_symbols":len(rows)-ready,"symbols":rows,"execution_authorized":False,"live_trading_enabled":False}
