"""Coordinated forecast lifecycle controller (local inputs; no execution).

Runs explicit outcome jobs with maturity guards, resumable job checkpoints,
and post-run read-only reconciliation/lifecycle views.
"""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path
from .forecast_ledger import load_forecast
from .outcome_batch import evaluate_outcome_batch
from .forecast_lifecycle import build_forecast_lifecycle_report
from .decision_forecast_reconciliation import build_decision_forecast_reconciliation
from .forecast_analytics import build_forecast_quality_report
from .pipeline_run_store import state_lock


def _dt(value):
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _seal_state(payload):
    body=dict(payload)
    body.pop("state_hash",None)
    body["state_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body

def _validate_state_jobs(entries):
    """Reject malformed or ambiguous persisted job records before resume."""
    allowed = {"RECORDED", "FAILED", "SKIPPED_NOT_MATURE"}
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("controller state job entries malformed")
        fid, status, index = entry.get("forecast_id"), entry.get("status"), entry.get("index")
        if not isinstance(fid, str) or not fid.strip() or status not in allowed:
            raise ValueError("controller state job entries malformed")
        if fid in seen:
            raise ValueError("controller state contains duplicate forecast_id")
        seen.add(fid)
        if index is not None and (not isinstance(index, int) or isinstance(index, bool) or index < 0):
            raise ValueError("controller state job index malformed")


def _atomic_write(path, payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    with tmp.open("w",encoding="utf-8") as stream:
        json.dump(_seal_state(payload),stream,sort_keys=True,ensure_ascii=False,allow_nan=False)
        stream.flush(); os.fsync(stream.fileno())
    tmp.replace(path)


def _run_forecast_lifecycle_controller_unlocked(ledger_root, jobs, *, as_of=None,
                                      state_path=None, resume=False):
    root=Path(ledger_root)
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    _dt(cutoff)
    if not isinstance(jobs,list): raise ValueError("jobs must be a list")
    seen=set(); normalized=[]
    for i,job in enumerate(jobs):
        if not isinstance(job,dict): raise ValueError(f"jobs[{i}] must be object")
        fid=job.get("forecast_id")
        if not isinstance(fid,str) or not fid.strip(): raise ValueError(f"jobs[{i}].forecast_id required")
        if fid in seen: raise ValueError("duplicate forecast_id jobs")
        seen.add(fid)
        evaluated=job.get("evaluated_at",cutoff)
        _dt(evaluated)
        if _dt(evaluated)>_dt(cutoff): raise ValueError(f"jobs[{i}].evaluated_at cannot follow controller cutoff")
        if not isinstance(job.get("bars_csv"),str) or not job["bars_csv"].strip():
            raise ValueError(f"jobs[{i}].bars_csv required")
        normalized.append({**job,"evaluated_at":evaluated})
    fingerprint=hashlib.sha256(json.dumps({"jobs":normalized,"cutoff":cutoff},sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    state_file=Path(state_path) if state_path else root/"controller_runs"/(fingerprint+".json")
    if state_file.exists():
        state=json.loads(state_file.read_text(encoding="utf-8"))
        if not resume: raise FileExistsError("controller state exists; pass resume=True")
        if state.get("schema_version")!="forecast-lifecycle-controller/0.1.0" or not isinstance(state.get("jobs"),list): raise ValueError("controller state schema invalid")
        claimed_hash=state.get("state_hash")
        if not isinstance(claimed_hash,str) or _seal_state(state).get("state_hash")!=claimed_hash:
            raise ValueError("controller state integrity seal invalid")
        if state.get("fingerprint")!=fingerprint: raise ValueError("resume fingerprint mismatch")
        _validate_state_jobs(state["jobs"])
    else:
        state={"schema_version":"forecast-lifecycle-controller/0.1.0","fingerprint":fingerprint,"jobs":[],"created_at":cutoff}
    completed={x["forecast_id"]:x for x in state["jobs"] if x.get("status")=="RECORDED"}
    results=[]
    eligible=[]
    for i,job in enumerate(normalized):
        fid=job["forecast_id"]
        if fid in completed:
            results.append(completed[fid]); continue
        forecast=load_forecast(root,fid)
        if _dt(cutoff)<_dt(forecast["horizon_end_at"]) or _dt(job["evaluated_at"])<_dt(forecast["horizon_end_at"]):
            item={"index":i,"forecast_id":fid,"status":"SKIPPED_NOT_MATURE","horizon_end_at":forecast["horizon_end_at"]}
            results.append(item); state["jobs"]=[x for x in state["jobs"] if x.get("forecast_id")!=fid]+[item];_atomic_write(state_file,state)
            continue
        eligible.append({**job,"index":i})
    if eligible:
        batch=evaluate_outcome_batch(root,[{k:v for k,v in job.items() if k!="index"} for job in eligible])
        for original,item in zip(eligible,batch["results"]):
            item={**item,"index":original["index"]}
            results.append(item)
            state["jobs"]=[x for x in state["jobs"] if x.get("forecast_id")!=original["forecast_id"]]+[item]
            _atomic_write(state_file,state)
    results.sort(key=lambda x:x.get("index",-1))
    lifecycle=build_forecast_lifecycle_report(root,as_of=cutoff)
    analytics=build_forecast_quality_report(root,as_of=cutoff)
    reconciliation=build_decision_forecast_reconciliation(root,forecast_root=root)
    status="PARTIAL_FAILURE" if any(x.get("status")=="FAILED" for x in results) else ("AWAITING_MATURITY" if any(x.get("status")=="SKIPPED_NOT_MATURE" for x in results) else "COMPLETED")
    report={"schema_version":"forecast-lifecycle-controller-report/0.1.0","status":status,"as_of":cutoff,"job_count":len(results),"results":results,"lifecycle":lifecycle,"analytics":analytics,"reconciliation":reconciliation,"state_path":str(state_file),"execution_authorized":False,"limitations":["Explicit CSV outcome inputs only; no automatic market data acquisition.","Outcome persistence is immutable; controller state is resumable, not a cross-ledger transaction.","No order execution, P&L, profitability or risk authorization implied."]}
    return report

def run_forecast_lifecycle_controller(ledger_root, jobs, *, as_of=None, state_path=None, resume=False):
    """Run under a cross-process lock, preserving tamper-evident resumable state."""
    root=Path(ledger_root)
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    _dt(cutoff)
    if not isinstance(jobs,list): raise ValueError("jobs must be a list")
    normalized=[]
    for job in jobs:
        evaluated=job.get("evaluated_at",cutoff) if isinstance(job,dict) else cutoff
        normalized.append({**job,"evaluated_at":evaluated} if isinstance(job,dict) else job)
    fingerprint=hashlib.sha256(json.dumps({"jobs":normalized,"cutoff":cutoff},sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    state_file=Path(state_path) if state_path else root/"controller_runs"/(fingerprint+".json")
    with state_lock(state_file):
        return _run_forecast_lifecycle_controller_unlocked(root,jobs,as_of=cutoff,state_path=state_file,resume=resume)
