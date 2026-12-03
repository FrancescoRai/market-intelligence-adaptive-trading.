"""Isolated, deterministic batch orchestration for review-only multi-symbol shadow cycles."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

def _canonical(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _digest(payload: dict) -> str:
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()

def _write_checkpoint(path: str | Path, request: dict, results: list[dict]) -> None:
    body={"schema_version":"multi-symbol-shadow-batch-checkpoint/0.1.0",
          "request":request,"results":results}
    body["checkpoint_hash"]=_digest(body)
    target=Path(path).expanduser();target.parent.mkdir(parents=True,exist_ok=True)
    encoded=_canonical(body)+"\n"
    tmp=target.with_name(target.name+".tmp")
    tmp.write_text(encoded,encoding="utf-8")
    tmp.replace(target)

def _load_checkpoint(path: str | Path, request: dict) -> list[dict]:
    try:
        value=json.loads(Path(path).expanduser().read_text(encoding="utf-8"),parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON value")))
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        raise ValueError(f"checkpoint cannot be read: {type(exc).__name__}") from None
    if not isinstance(value,dict) or value.get("schema_version")!="multi-symbol-shadow-batch-checkpoint/0.1.0":
        raise ValueError("unsupported batch checkpoint schema")
    unsigned={key:item for key,item in value.items() if key!="checkpoint_hash"}
    if value.get("checkpoint_hash")!=_digest(unsigned):
        raise ValueError("batch checkpoint hash mismatch")
    if value.get("request")!=request:
        raise ValueError("batch checkpoint request does not match symbols, timeframes and cutoff")
    results=value.get("results")
    if not isinstance(results,list):raise ValueError("batch checkpoint results must be a list")
    by_symbol={}
    for item in results:
        if not isinstance(item,dict) or item.get("symbol") not in request["symbols"] or item.get("symbol") in by_symbol:
            raise ValueError("batch checkpoint contains invalid or duplicate symbols")
        if item.get("status")=="COMPLETED_REVIEW":
            packet=item.get("packet")
            if not isinstance(packet,dict) or item.get("packet_content_hash")!=_digest(packet):
                raise ValueError("batch checkpoint contains a missing or tampered completed packet")
        elif item.get("status")!="FAILED":
            raise ValueError("batch checkpoint contains an unsupported result status")
        by_symbol[item["symbol"]]=item
    return [by_symbol[symbol] for symbol in request["symbols"] if symbol in by_symbol]

def run_batch(*, symbols, cycle_runner: Callable, timeframes=("M15","H1","H4","D1"), as_of=None, runner_kwargs=None,
              checkpoint_path=None, resume_from=None, request_metadata=None):
    """Run isolated cycles, atomically checkpoint each result, and resume exact compatible runs."""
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
    request={"as_of":cutoff,"symbols":list(symbols),"timeframes":list(timeframes)}
    if request_metadata is not None:
        _canonical(request_metadata)
        request["metadata"]=request_metadata
    if resume_from is not None and checkpoint_path is None:
        raise ValueError("checkpoint_path is required when resuming")
    results=_load_checkpoint(resume_from,request) if resume_from is not None else []
    result_by_symbol={item["symbol"]:item for item in results}
    for symbol in symbols:
        if result_by_symbol.get(symbol,{}).get("status")=="COMPLETED_REVIEW":
            continue
        try:
            packet=cycle_runner(symbol=symbol,timeframes=tuple(timeframes),as_of=cutoff,**(runner_kwargs or {}))
            if not isinstance(packet,dict): raise TypeError("cycle runner must return dict")
            result={"symbol":symbol,"status":"COMPLETED_REVIEW","cycle_status":packet.get("status",packet.get("cycle_gate_summary",{}).get("status")),"packet_hash":packet.get("packet_hash"),"packet_content_hash":_digest(packet),"packet":packet}
        except Exception as exc:
            result={"symbol":symbol,"status":"FAILED","error_type":type(exc).__name__,"error":str(exc)}
        result_by_symbol[symbol]=result
        results=[result_by_symbol[s] for s in symbols if s in result_by_symbol]
        if checkpoint_path is not None:_write_checkpoint(checkpoint_path,request,results)
    results=[result_by_symbol[s] for s in symbols]
    counts={}
    for item in results: counts[item["status"]]=counts.get(item["status"],0)+1
    body={"schema_version":"multi-symbol-shadow-batch/0.1.0","as_of":cutoff,"symbols":list(symbols),"timeframes":list(timeframes),"results":results,"summary":{"requested":len(symbols),"completed":counts.get("COMPLETED_REVIEW",0),"failed":counts.get("FAILED",0),"cycle_status_counts":{}},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    for item in results:
        if item["status"]=="COMPLETED_REVIEW":
            status=str(item.get("cycle_status") or "UNSPECIFIED")
            body["summary"]["cycle_status_counts"][status]=body["summary"]["cycle_status_counts"].get(status,0)+1
    body["batch_hash"]=_digest(body)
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
