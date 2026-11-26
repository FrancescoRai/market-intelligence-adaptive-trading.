"""Batch outcome evaluation from explicit local CSV bar archives."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .outcome_evaluator import evaluate_and_record_outcome


def evaluate_outcome_batch(root: str | Path, jobs: list[dict]) -> dict:
    if not isinstance(jobs, list):
        raise ValueError("jobs must be a list")
    results = []
    seen = set()
    for index, job in enumerate(jobs):
        if not isinstance(job, dict):
            results.append({"index": index, "status": "FAILED", "error": "job must be object"})
            continue
        forecast_id = job.get("forecast_id")
        if not isinstance(forecast_id, str) or not forecast_id.strip():
            results.append({"index": index, "status": "FAILED", "error": "forecast_id missing"})
            continue
        if forecast_id in seen:
            results.append({"index": index, "forecast_id": forecast_id, "status": "FAILED", "error": "duplicate forecast_id in batch"})
            continue
        seen.add(forecast_id)
        bars_path = job.get("bars_csv")
        evaluated_at = job.get("evaluated_at")
        if not isinstance(bars_path, str) or not bars_path.strip() or not isinstance(evaluated_at, str):
            results.append({"index": index, "forecast_id": forecast_id, "status": "FAILED", "error": "bars_csv and evaluated_at are required"})
            continue
        try:
            bars = pd.read_csv(Path(bars_path).expanduser())
            result = evaluate_and_record_outcome(root, forecast_id, bars, evaluated_at=evaluated_at)
            results.append({"index": index, "forecast_id": forecast_id, "status": "RECORDED", "path": result["path"], "outcome_status": result["outcome"]["outcome_status"]})
        except Exception as exc:
            # A malformed file or an unexpected evaluator exception must not abort later jobs.
            results.append({"index": index, "forecast_id": forecast_id, "status": "FAILED", "error": f"{type(exc).__name__}: {exc}"})
    recorded = sum(item.get("status") == "RECORDED" for item in results)
    failed = len(results) - recorded
    return {"schema_version": "outcome-batch/0.1.0", "job_count": len(results), "recorded_count": recorded, "failed_count": failed, "results": results, "execution_authorized": False, "limitations": ["Batch consumes explicit local CSV files only; it does not acquire bars or infer missing data.", "Outcome evaluation is not profitability analysis or execution verification."]}
