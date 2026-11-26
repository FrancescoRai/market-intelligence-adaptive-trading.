"""Explicit staged forecast pipeline orchestration with durable checkpoints."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from .scenario_forecast_pipeline import freeze_review_forecast
from .outcome_batch import evaluate_outcome_batch
from .forecast_lifecycle import build_forecast_lifecycle_report
from .forecast_analytics import build_forecast_quality_report
from .decision_forecast_reconciliation import build_decision_forecast_reconciliation
from .pipeline_run_store import create_or_resume, checkpoint, read_run_state

def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def _cached(state, phase):
    # Latest checkpoint governs resume; stale successes cannot mask later attempts.
    latest = next((item for item in reversed(state.get("checkpoints", []))
                   if item.get("phase") == phase), None)
    if not isinstance(latest, dict) or latest.get("status") != "COMPLETED":
        return None
    details = latest.get("details")
    result = details.get("result") if isinstance(details, dict) else None
    if not isinstance(result, dict) or result.get("status") in {"FAILED", "SKIPPED_NOT_MATURE"}:
        return None
    return result

def _validate_config(cfg):
    """Reject malformed top-level pipeline configuration before touching run state."""
    if not isinstance(cfg, dict):
        raise ValueError("pipeline config must be object")
    for field in ("freeze_jobs", "outcome_jobs", "provenance_inputs"):
        value = cfg.get(field, [])
        if not isinstance(value, list):
            raise ValueError(f"{field} must be a list")
    for field in ("template_registry", "as_of"):
        value = cfg.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{field} must be a non-empty string when provided")
    for index, job in enumerate(cfg.get("freeze_jobs", [])):
        if not isinstance(job, dict):
            raise ValueError(f"freeze_jobs[{index}] must be an object")
        if not isinstance(job.get("review"), str) or not job["review"].strip():
            raise ValueError(f"freeze_jobs[{index}].review must be a non-empty path")
        if not job.get("template_id") and (not isinstance(job.get("template"), str) or not job["template"].strip()):
            raise ValueError(f"freeze_jobs[{index}].template must be a non-empty path unless template_id is used")
    for index, job in enumerate(cfg.get("outcome_jobs", [])):
        if not isinstance(job, dict):
            raise ValueError(f"outcome_jobs[{index}] must be an object")
        if not isinstance(job.get("forecast_id"), str) or not job["forecast_id"].strip():
            raise ValueError(f"outcome_jobs[{index}].forecast_id must be non-empty")
        if not isinstance(job.get("evaluated_at"), str) or not job["evaluated_at"].strip():
            raise ValueError(f"outcome_jobs[{index}].evaluated_at must be non-empty")
    for index, item in enumerate(cfg.get("provenance_inputs", [])):
        if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not item["path"].strip():
            raise ValueError(f"provenance_inputs[{index}] must contain a non-empty path")
        if item.get("role") is not None and (not isinstance(item["role"], str) or not item["role"].strip()):
            raise ValueError(f"provenance_inputs[{index}].role must be a non-empty string")
    return cfg


def _awaiting_maturity(outcomes):
    return any(
        isinstance(item, dict) and item.get("status") == "SKIPPED_NOT_MATURE"
        for item in outcomes
    )


def _has_failures(freeze_results, outcomes):
    return any(isinstance(item, dict) and item.get("status") == "FAILED"
               for item in freeze_results + outcomes)


def _pipeline_status(freeze_results, outcomes):
    if _awaiting_maturity(outcomes):
        return "AWAITING_OUTCOME_MATURITY"
    if _has_failures(freeze_results, outcomes):
        return "PARTIAL_FAILURE"
    return "COMPLETED"


def _run_forecast_pipeline_unlocked(config_path: str | Path, ledger_root: str | Path, *, as_of: str | None = None, resume: bool=False, run_id: str | None=None, state_path: str | Path | None=None) -> dict:
    config_path=Path(config_path).expanduser().resolve()
    cfg=_read(config_path)
    cfg=_validate_config(cfg)
    base=config_path.parent
    root=Path(ledger_root).expanduser()
    if not root.is_absolute(): root=(base/root).resolve()
    fingerprint=_hash({"config":cfg,"as_of":as_of})
    run_id=run_id or "pipeline_"+fingerprint[:24]
    state_file=Path(state_path).expanduser().resolve() if state_path else (base/".pipeline_runs"/(run_id+".json")).resolve()
    state=create_or_resume(state_file,run_id,fingerprint,resume=resume)
    registry=None
    registry_path=cfg.get("template_registry")
    if registry_path:
        from .forecast_template_registry import load_registry
        registry=load_registry((base/registry_path).resolve())
    freeze_results=[]
    for i,job in enumerate(cfg.get("freeze_jobs",[])):
        phase=f"freeze:{i}"
        cached=_cached(state,phase)
        if cached is not None:
            freeze_results.append(cached); continue
        try:
            if not isinstance(job,dict): raise ValueError("freeze job must be object")
            review_path=(base/str(job["review"])).resolve()
            review=_read(review_path)
            if job.get("template_id"):
                if registry is None: raise ValueError("template_id requires template_registry in config")
                from .forecast_template_registry import resolve_template
                scenario_id=job.get("scenario_id")
                if not isinstance(scenario_id,str) or not scenario_id.strip(): raise ValueError("registry template freeze job requires scenario_id")
                template=resolve_template(registry,job["template_id"],instrument=review.get("instrument"),timeframe=job.get("timeframe"))
                template["scenario_id"]=scenario_id
            else:
                template_path=(base/str(job["template"])).resolve()
                template=_read(template_path)
            result={"index":i,"status":"FROZEN",**freeze_review_forecast(review,template,root)}
        except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
            result={"index":i,"status":"FAILED","error":f"{type(exc).__name__}: {exc}"}
        freeze_results.append(result)
        checkpoint(state_file,phase,"COMPLETED",{"result":result})
        state=read_run_state(state_file)
    outcomes=[]
    jobs=cfg.get("outcome_jobs",[])
    normalized=[]; skipped=[]
    from .forecast_ledger import load_forecast
    for index,job in enumerate(jobs):
        phase=f"outcome:{index}"
        cached=_cached(state,phase)
        if cached is not None:
            outcomes.append(cached); continue
        result_item=None
        if not isinstance(job,dict):
            result_item={"index":index,"status":"FAILED","error":"outcome job must be object"}
        else:
            item=dict(job)
            try:
                forecast=load_forecast(root,item.get("forecast_id",""))
                horizon=forecast["horizon_end_at"]
                evaluated_at=item.get("evaluated_at")
                if not isinstance(evaluated_at,str): raise ValueError("evaluated_at missing")
                def parse_dt(value):
                    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
                    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timestamp timezone required")
                    return dt
                if parse_dt(evaluated_at)<parse_dt(horizon):
                    result_item={"index":index,"forecast_id":item.get("forecast_id"),"status":"SKIPPED_NOT_MATURE","horizon_end_at":horizon}
                else:
                    if isinstance(item.get("bars_csv"),str):
                        p=Path(item["bars_csv"]).expanduser()
                        item["bars_csv"]=str((base/p).resolve()) if not p.is_absolute() else str(p)
                    batch=evaluate_outcome_batch(root,[item])["results"]
                    result_item=batch[0] if batch else {"index":index,"status":"FAILED","error":"empty evaluator result"}
                    result_item.setdefault("index",index)
            except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
                result_item={"index":index,"status":"FAILED","error":f"{type(exc).__name__}: {exc}"}
        outcomes.append(result_item)
        checkpoint(state_file,phase,"RUNNING" if result_item.get("status")=="SKIPPED_NOT_MATURE" else "COMPLETED",{"result":result_item})
        state=read_run_state(state_file)
    cutoff=as_of or cfg.get("as_of") or datetime.now(timezone.utc).isoformat()
    lifecycle=build_forecast_lifecycle_report(root,as_of=cutoff)
    analytics=build_forecast_quality_report(root,as_of=cutoff)
    reconciliation=build_decision_forecast_reconciliation(root,forecast_root=root)
    from .pipeline_provenance import build_manifest
    provenance_inputs=[]
    def add_provenance(role, raw):
        if isinstance(raw,str):
            p=Path(raw); p=(base/p).resolve() if not p.is_absolute() else p.resolve()
            provenance_inputs.append({"role":role,"path":str(p)})
    add_provenance("template_registry",cfg.get("template_registry"))
    for job in cfg.get("freeze_jobs",[]):
        if isinstance(job,dict):
            add_provenance("market_review",job.get("review"))
            add_provenance("forecast_template",job.get("template"))
    for job in cfg.get("outcome_jobs",[]):
        if isinstance(job,dict): add_provenance("outcome_bars",job.get("bars_csv"))
    for entry in cfg.get("provenance_inputs",[]):
        if isinstance(entry,dict): add_provenance(entry.get("role","input"),entry.get("path"))
    provenance=build_manifest(run_id=run_id,config_path=config_path,inputs=provenance_inputs)
    body={"schema_version":"forecast-pipeline-report/0.1.0","config_path":str(config_path),"provenance_manifest":provenance,
      "as_of":cutoff,"freeze_jobs":freeze_results,"outcome_jobs":outcomes,
      "lifecycle":lifecycle,"analytics":analytics,"decision_forecast_reconciliation":reconciliation,"execution_authorized":False,
      "risk_review":"NOT_PERFORMED","run_id":run_id,"state_path":str(state_file),
      "limitations":["Orchestrates explicit local review/template/CSV inputs only; no data acquisition.","Checkpoint resume caches job results; OS locks serialize run/state mutations on the local filesystem, but distributed/network-filesystem guarantees are not established.","Lifecycle and analytics are descriptive; no risk approval, profitability claim or execution authorization."]}
    pending_maturity = _awaiting_maturity(outcomes)
    has_failures = _has_failures(freeze_results, outcomes)
    body["pipeline_status"] = _pipeline_status(freeze_results, outcomes)
    fingerprint_report=_hash(body)
    body["report_id"]="pipeline_"+fingerprint_report[:32]
    body["input_fingerprint"]=fingerprint_report
    final_status = "RUNNING" if (pending_maturity or has_failures) else "COMPLETED"
    checkpoint(state_file,"pipeline:final",final_status,{"report_id":body["report_id"],"report_fingerprint":fingerprint_report,"pipeline_status":body["pipeline_status"]})
    return body


def run_forecast_pipeline(config_path, ledger_root, *, as_of=None, resume=False, run_id=None, state_path=None):
    """Serialize run orchestration for a given state file with a fail-fast lock."""
    config_path=Path(config_path).expanduser().resolve()
    cfg=_read(config_path)
    cfg=_validate_config(cfg)
    base=config_path.parent
    fingerprint=_hash({"config":cfg,"as_of":as_of})
    identity=run_id or "pipeline_"+fingerprint[:24]
    state_file=Path(state_path).expanduser().resolve() if state_path else (base/".pipeline_runs"/(identity+".json")).resolve()
    from .pipeline_run_lock import run_lock
    with run_lock(str(state_file)+".run.lock"):
        return _run_forecast_pipeline_unlocked(config_path,ledger_root,as_of=as_of,resume=resume,run_id=run_id,state_path=state_path)
