"""Filesystem-only readiness inspection for local multi-symbol shadow batches."""
from __future__ import annotations
from pathlib import Path
from datetime import date


def _safe(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in value)


def inspect_batch_data(*, symbols, timeframes, market_data_root):
    if not isinstance(symbols,(list,tuple)) or not symbols or any(not isinstance(s,str) or not s.strip() for s in symbols):
        raise ValueError("symbols must be a non-empty sequence")
    if not isinstance(timeframes,(list,tuple)) or not timeframes or any(not isinstance(t,str) or not t.strip() for t in timeframes):
        raise ValueError("timeframes must be a non-empty sequence")
    normalized_symbols=[s.strip().casefold() for s in symbols]
    normalized_timeframes=[t.strip().upper() for t in timeframes]
    if len(set(normalized_symbols))!=len(normalized_symbols): raise ValueError("duplicate symbols after normalization")
    if len(set(normalized_timeframes))!=len(normalized_timeframes): raise ValueError("duplicate timeframes after normalization")
    if any("/" in t or "\\" in t or t in {".",".."} for t in normalized_timeframes): raise ValueError("unsafe timeframe path")
    symbols=[s.strip() for s in symbols]
    timeframes=normalized_timeframes
    safe_symbols=[_safe(s) for s in symbols]
    if len(set(safe_symbols))!=len(safe_symbols): raise ValueError("symbol names collide after path sanitization")
    root=Path(market_data_root).expanduser().resolve()
    rows=[]
    for symbol,safe in zip(symbols,safe_symbols):
        checks=[]
        for tf in timeframes:
            folder=root/safe/tf
            partitions=sorted(folder.glob("date=*/bars.parquet")) if folder.is_dir() else []
            partition_dates=set()
            malformed_date_partitions=[]
            for p in partitions:
                raw_date=p.parent.name[5:] if p.parent.name.startswith("date=") else ""
                try:
                    if len(raw_date)!=10: raise ValueError
                    date.fromisoformat(raw_date)
                    partition_dates.add(raw_date)
                except ValueError:
                    malformed_date_partitions.append(p.as_posix())
            partition_dates=sorted(partition_dates)
            empty=[p.as_posix() for p in partitions if not p.is_file() or p.stat().st_size==0]
            valid=[p for p in partitions if p.is_file() and p.stat().st_size>0]
            status="MISSING" if not partitions else "INVALID" if empty or len(valid)!=len(partitions) else "AVAILABLE"
            checks.append({"timeframe":tf,"partition_count":len(partitions),"date_partition_count":len(partition_dates),"oldest_partition_date":partition_dates[0] if partition_dates else None,"latest_partition_date":partition_dates[-1] if partition_dates else None,"malformed_date_partitions":malformed_date_partitions,"valid_partition_count":len(valid),"empty_or_invalid_files":empty,"partition_files":[p.as_posix() for p in partitions],"status":"INVALID" if malformed_date_partitions and status=="AVAILABLE" else status})
        missing=[x["timeframe"] for x in checks if x["status"]=="MISSING"]
        invalid=[x["timeframe"] for x in checks if x["status"]=="INVALID"]
        symbol_status="READY" if not missing and not invalid else "INCOMPLETE" if missing and not invalid else "INVALID_DATA" if invalid and not missing else "INCOMPLETE_INVALID"
        rows.append({"symbol":symbol,"status":symbol_status,"missing_timeframes":missing,"invalid_timeframes":invalid,"timeframes":checks})
    ready=sum(r["status"]=="READY" for r in rows)
    invalid=sum(r["status"] in {"INVALID_DATA","INCOMPLETE_INVALID"} for r in rows)
    status="READY" if ready==len(rows) else "INVALID" if invalid else "INCOMPLETE"
    status_counts={}
    for row in rows: status_counts[row["status"]]=status_counts.get(row["status"],0)+1
    return {"schema_version":"batch-data-preflight/0.3.0","status":status,"market_data_root":str(root),"requested_symbols":len(rows),"ready_symbols":ready,"incomplete_symbols":len(rows)-ready,"invalid_symbols":invalid,"status_counts":status_counts,"symbols":rows,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
