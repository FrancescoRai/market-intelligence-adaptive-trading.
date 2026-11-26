"""Local review bridge: contextual snapshots into existing unified review pipeline."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import json
import hashlib

from .unified_intelligence_review_pipeline import run_unified_review


def review_context_scenario_bundle(context: dict, scenarios: dict, *, as_of: str | None=None, output_dir: str | Path | None=None) -> dict:
    if context.get("schema_version")!="integrated-market-context/0.1.0":
        raise ValueError("context schema mismatch")
    if scenarios.get("schema_version")!="conditional-scenarios/0.1.0":
        raise ValueError("scenario schema mismatch")
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    context_cut=datetime.fromisoformat(context["as_of"].replace("Z","+00:00"))
    review_cut=datetime.fromisoformat(cutoff.replace("Z","+00:00"))
    if context_cut>review_cut: raise ValueError("context is newer than review cutoff")
    scenario_cut=datetime.fromisoformat(scenarios["as_of"].replace("Z","+00:00"))
    if scenario_cut>review_cut: raise ValueError("scenario bundle newer than review cutoff")
    bundle={
      "as_of":cutoff,
      "decisions":[],
      "scenarios":scenarios.get("candidates",[]),
      "forecasts":[],
      "risk_reviews":{},
      "operational_inputs":{
        "data_context_hash":context.get("bundle_hash"),
        "scenario_bundle_hash":scenarios.get("bundle_hash"),
        "forecast_data_available":False,
        "decision_records_available":False,
        "live_execution_disabled":True,
      },
    }
    result=run_unified_intelligence_review(bundle)
    result["context_hash"]=context.get("bundle_hash")
    result["scenario_hash"]=scenarios.get("bundle_hash")
    result["limitations"]=list(result.get("limitations",[]))+[
      "Bridge does not create forecasts, decisions, or risk approvals.",
      "Context/scenario-only review should be expected to be incomplete and blocked.",
    ]
    report_body=dict(result);report_body.pop("report_hash",None)
    result["report_hash"]=hashlib.sha256(json.dumps(report_body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
    if output_dir:
      root=Path(output_dir);root.mkdir(parents=True,exist_ok=True)
      path=root/(result.get("report_hash","review")+".json")
      if path.exists():
        prior=json.loads(path.read_text(encoding="utf-8"))
        if prior.get("report_hash")!=result.get("report_hash"):raise FileExistsError("review report collision")
      else:
        tmp=path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
        tmp.replace(path)
      result["report_path"]=str(path)
    return result
