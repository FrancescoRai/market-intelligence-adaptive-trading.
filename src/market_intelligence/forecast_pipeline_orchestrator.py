"""Explicit staged forecast pipeline orchestration (no execution authorization)."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from .scenario_forecast_pipeline import freeze_review_forecast
from .outcome_batch import evaluate_outcome_batch
from .forecast_lifecycle import build_forecast_lifecycle_report
from .forecast_analytics import build_forecast_quality_report

def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def run_forecast_pipeline(config_path: str | Path, ledger_root: str | Path, *, as_of: str | None = None) -> dict:
    config_path=Path(config_path).expanduser().resolve()
    cfg=_read(config_path)
    if not isinstance(cfg,dict): raise ValueError("pipeline config must be object")
    base=config_path.parent
    root=Path(ledger_root).expanduser()
    if not root.is_absolute(): root=(base/root).resolve()
    registry=None
    registry_path=cfg.get("template_registry")
    if registry_path:
        from .forecast_template_registry import load_registry, resolve_template
        registry=load_registry((base/registry_path).resolve())
    freeze_results=[]
    for i,job in enumerate(cfg.get("freeze_jobs",[])):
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
            result=freeze_review_forecast(review,template,root)
            freeze_results.append({"index":i,"status":"FROZEN",**result})
        except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
            freeze_results.append({"index":i,"status":"FAILED","error":f"{type(exc).__name__}: {exc}"})
    outcomes=[]
    jobs=cfg.get("outcome_jobs",[])
    normalized=[]; skipped=[]
    from .forecast_ledger import load_forecast
    for index,job in enumerate(jobs):
        if not isinstance(job,dict): normalized.append(job); continue
        item=dict(job)
        try:
            forecast=load_forecast(root,item.get("forecast_id",""))
            horizon=forecast["horizon_end_at"]
            evaluated_at=item.get("evaluated_at")
            if not isinstance(evaluated_at,str): raise ValueError("evaluated_at missing")
            def parse_dt(value):
                from datetime import datetime
                dt=datetime.fromisoformat(value.replace("Z","+00:00"))
                if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timestamp timezone required")
                return dt
            if parse_dt(evaluated_at)<parse_dt(horizon):
                skipped.append({"index":index,"forecast_id":item.get("forecast_id"),"status":"SKIPPED_NOT_MATURE","horizon_end_at":horizon})
                continue
        except (ValueError,OSError,KeyError) as exc:
            normalized.append(item); continue
        if isinstance(item.get("bars_csv"),str):
            p=Path(item["bars_csv"]).expanduser()
            item["bars_csv"]=str((base/p).resolve()) if not p.is_absolute() else str(p)
        normalized.append(item)
    if normalized:
        try: outcomes=evaluate_outcome_batch(root,normalized)["results"]
        except (ValueError,OSError,KeyError) as exc: outcomes=[{"status":"FAILED","error":f"{type(exc).__name__}: {exc}"}]
    outcomes.extend(skipped)
    cutoff=as_of or cfg.get("as_of") or datetime.now(timezone.utc).isoformat()
    lifecycle=build_forecast_lifecycle_report(root,as_of=cutoff)
    analytics=build_forecast_quality_report(root)
    body={"schema_version":"forecast-pipeline-report/0.1.0","config_path":str(config_path),
      "as_of":cutoff,"freeze_jobs":freeze_results,"outcome_jobs":outcomes,
      "lifecycle":lifecycle,"analytics":analytics,"execution_authorized":False,
      "risk_review":"NOT_PERFORMED","limitations":["Orchestrates explicit local review/template/CSV inputs only; no data acquisition.","Lifecycle and analytics are descriptive; no risk approval, profitability claim or execution authorization."]}
    fingerprint=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    body["report_id"]="pipeline_"+fingerprint[:32]
    body["input_fingerprint"]=fingerprint
    return body
