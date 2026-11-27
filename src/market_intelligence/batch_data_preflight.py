"""Filesystem-only readiness inspection for local multi-symbol shadow batches."""
from __future__ import annotations
from pathlib import Path


def _safe(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in value)


def inspect_batch_data(*, symbols, timeframes, market_data_root):
    if not isinstance(symbols,(list,tuple)) or not symbols or any(not isinstance(s,str) or not s.strip() for s in symbols):
        raise ValueError("symbols must be a non-empty sequence")
    if not isinstance(timeframes,(list,tuple)) or not timeframes or any(not isinstance(t,str) or not t.strip() for t in timeframes):
        raise ValueError("timeframes must be a non-empty sequence")
    if len(set(symbols))!=len(symbols): raise ValueError("duplicate symbols are not allowed")
    if len(set(timeframes))!=len(timeframes): raise ValueError("duplicate timeframes are not allowed")
    safe_symbols=[_safe(s) for s in symbols]
    if len(set(safe_symbols))!=len(safe_symbols): raise ValueError("symbol names collide after path sanitization")
    root=Path(market_data_root).expanduser().resolve()
    rows=[]
    for symbol,safe in zip(symbols,safe_symbols):
        checks=[]
        for tf in timeframes:
            folder=root/safe/tf
            partitions=sorted(folder.glob("date=*/bars.parquet")) if folder.is_dir() else []
            empty=[p.as_posix() for p in partitions if not p.is_file() or p.stat().st_size==0]
            valid=[p for p in partitions if p.is_file() and p.stat().st_size>0]
            status="MISSING" if not partitions else "INVALID" if empty or len(valid)!=len(partitions) else "AVAILABLE"
            checks.append({"timeframe":tf,"partition_count":len(partitions),"valid_partition_count":len(valid),"empty_or_invalid_files":empty,"partition_files":[p.as_posix() for p in partitions],"status":status})
        missing=[x["timeframe"] for x in checks if x["status"]=="MISSING"]
        invalid=[x["timeframe"] for x in checks if x["status"]=="INVALID"]
        symbol_status="READY" if not missing and not invalid else "INCOMPLETE" if missing and not invalid else "INVALID_DATA" if invalid and not missing else "INCOMPLETE_INVALID"
        rows.append({"symbol":symbol,"status":symbol_status,"missing_timeframes":missing,"invalid_timeframes":invalid,"timeframes":checks})
    ready=sum(r["status"]=="READY" for r in rows)
    return {"schema_version":"batch-data-preflight/0.2.0","market_data_root":str(root),"requested_symbols":len(rows),"ready_symbols":ready,"incomplete_symbols":len(rows)-ready,"symbols":rows,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
