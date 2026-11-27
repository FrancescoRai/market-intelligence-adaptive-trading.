"""Isolated, deterministic batch orchestration for review-only multi-symbol shadow cycles."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

def _canonical(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def run_batch(*, symbols, cycle_runner: Callable, timeframes=("M15","H1","H4","D1"), as_of=None, runner_kwargs=None):
    """Run each symbol independently; failures are captured and do not abort peers."""
    if not isinstance(symbols,(list,tuple)) or not symbols or any(not isinstance(s,str) or not s.strip() for s in symbols):
        raise ValueError("symbols must be a non-empty list/tuple of non-empty strings")
    normalized_symbols=[s.strip().casefold() for s in symbols]
    normalized_timeframes=[t.strip().upper() for t in timeframes]
    if len(set(normalized_symbols))!=len(normalized_symbols): raise ValueError("duplicate symbols after normalization")
    if len(set(normalized_timeframes))!=len(normalized_timeframes): raise ValueError("duplicate timeframes after normalization")
    if any("/" in t or "\\" in t or t in {".",".."} for t in normalized_timeframes): raise ValueError("unsafe timeframe path")
    symbols=[s.strip() for s in symbols]
    timeframes=normalized_timeframes
    if not isinstance(timeframes,(list,tuple)) or not timeframes or any(not isinstance(tf,str) or not tf.strip() for tf in timeframes):
        raise ValueError("timeframes must be a non-empty list/tuple")
    if not callable(cycle_runner): raise ValueError("cycle_runner must be callable")
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    try:
        dt=datetime.fromisoformat(str(cutoff).replace("Z","+00:00"))
        if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError
        cutoff=dt.astimezone(timezone.utc).isoformat()
    except (TypeError,ValueError): raise ValueError("as_of must be timezone-aware ISO timestamp") from None
    results=[]
    for symbol in symbols:
        try:
            packet=cycle_runner(symbol=symbol,timeframes=tuple(timeframes),as_of=cutoff,**(runner_kwargs or {}))
            if not isinstance(packet,dict): raise TypeError("cycle runner must return dict")
            results.append({"symbol":symbol,"status":"COMPLETED_REVIEW","cycle_status":packet.get("status",packet.get("cycle_gate_summary",{}).get("status")),"packet_hash":packet.get("packet_hash"),"packet":packet})
        except Exception as exc:
            results.append({"symbol":symbol,"status":"FAILED","error_type":type(exc).__name__,"error":str(exc)})
    counts={}
    for item in results: counts[item["status"]]=counts.get(item["status"],0)+1
    body={"schema_version":"multi-symbol-shadow-batch/0.1.0","as_of":cutoff,"symbols":list(symbols),"timeframes":list(timeframes),"results":results,"summary":{"requested":len(symbols),"completed":counts.get("COMPLETED_REVIEW",0),"failed":counts.get("FAILED",0),"cycle_status_counts":{}},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    for item in results:
        if item["status"]=="COMPLETED_REVIEW":
            status=str(item.get("cycle_status") or "UNSPECIFIED")
            body["summary"]["cycle_status_counts"][status]=body["summary"]["cycle_status_counts"].get(status,0)+1
    body["batch_hash"]=hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body

def persist_batch(batch:dict, root:str|Path)->Path:
    if not isinstance(batch,dict) or batch.get("schema_version")!="multi-symbol-shadow-batch/0.1.0": raise ValueError("invalid batch")
    expected=hashlib.sha256(_canonical({k:v for k,v in batch.items() if k!="batch_hash"}).encode("utf-8")).hexdigest()
    if batch.get("batch_hash")!=expected: raise ValueError("batch hash mismatch")
    path=Path(root)/(expected+".json");path.parent.mkdir(parents=True,exist_ok=True)
    encoded=_canonical(batch)+"\n"
    if path.exists():
        if path.read_text(encoding="utf-8")!=encoded: raise FileExistsError("immutable batch collision")
        return path
    tmp=path.with_suffix(".tmp");tmp.write_text(encoded,encoding="utf-8");tmp.replace(path);return path
