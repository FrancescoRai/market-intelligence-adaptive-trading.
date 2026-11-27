"""Filesystem-only readiness inspection for local multi-symbol shadow batches."""
from __future__ import annotations
from pathlib import Path


def _safe(value: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in value)


def _deep_inspect(path):
    import pandas as pd
    try:
        frame=pd.read_parquet(path)
        issues=[]
        missing=sorted({"time","open","high","low","close"}-set(frame.columns))
        if missing: issues.append("MISSING_COLUMNS:"+",".join(missing))
        if frame.empty: issues.append("EMPTY_DATASET")
        if not missing and not frame.empty:
            t=pd.to_datetime(frame["time"],utc=True,errors="coerce")
            if t.isna().any(): issues.append("INVALID_TIMESTAMPS")
            if t.duplicated().any(): issues.append("DUPLICATE_TIMESTAMPS")
            if not t.is_monotonic_increasing: issues.append("TIME_NOT_SORTED")
            vals={k:pd.to_numeric(frame[k],errors="coerce") for k in ("open","high","low","close")}
            for k,v in vals.items():
                if v.isna().any(): issues.append("INVALID_NUMERIC:"+k)
            if not any(x.startswith("INVALID_NUMERIC") for x in issues):
                o,h,l,c=[vals[k] for k in ("open","high","low","close")]
                if ((h<l)|(h<o)|(h<c)|(l>o)|(l>c)).any(): issues.append("OHLC_GEOMETRY_INVALID")
        return {"row_count":len(frame),"issues":sorted(set(issues)),"status":"INVALID" if issues else "PASS"}
    except Exception as exc:
        return {"row_count":None,"issues":["PARQUET_READ_ERROR:"+type(exc).__name__],"status":"INVALID"}

def inspect_batch_data(*, symbols, timeframes, market_data_root, deep_scan=False):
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
            partition_dates=sorted({p.parent.name[5:] for p in partitions if p.parent.name.startswith("date=") and len(p.parent.name[5:])==10})
            malformed_date_partitions=[p.as_posix() for p in partitions if not p.parent.name.startswith("date=") or len(p.parent.name[5:])!=10]
            empty=[p.as_posix() for p in partitions if not p.is_file() or p.stat().st_size==0]
            valid=[p for p in partitions if p.is_file() and p.stat().st_size>0]
            status="MISSING" if not partitions else "INVALID" if empty or len(valid)!=len(partitions) else "AVAILABLE"
            checks.append({"timeframe":tf,"partition_count":len(partitions),"date_partition_count":len(partition_dates),"oldest_partition_date":partition_dates[0] if partition_dates else None,"latest_partition_date":partition_dates[-1] if partition_dates else None,"malformed_date_partitions":malformed_date_partitions,"valid_partition_count":len(valid),"empty_or_invalid_files":empty,"partition_files":[p.as_posix() for p in partitions],"status":"INVALID" if malformed_date_partitions and status=="AVAILABLE" else status})
        missing=[x["timeframe"] for x in checks if x["status"]=="MISSING"]
        invalid=[x["timeframe"] for x in checks if x["status"]=="INVALID"]
        symbol_status="READY" if not missing and not invalid else "INCOMPLETE" if missing and not invalid else "INVALID_DATA" if invalid and not missing else "INCOMPLETE_INVALID"
        rows.append({"symbol":symbol,"status":symbol_status,"missing_timeframes":missing,"invalid_timeframes":invalid,"timeframes":checks})
    ready=sum(r["status"]=="READY" for r in rows)
    return {"schema_version":"batch-data-preflight/0.3.0","deep_scan_enabled":bool(deep_scan),"market_data_root":str(root),"requested_symbols":len(rows),"ready_symbols":ready,"incomplete_symbols":len(rows)-ready,"symbols":rows,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
