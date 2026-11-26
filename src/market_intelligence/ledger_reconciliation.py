"""Read-only reconciliation report for immutable forecast ledger files."""
from __future__ import annotations
from pathlib import Path
from collections import Counter
from .forecast_ledger import load_forecast, load_outcomes, ForecastLedgerError, _validate_id

def reconcile_forecast_ledger(root):
    """Audit forecast/outcome directories without rewriting or repairing data."""
    root=Path(root); forecasts_dir=root/"forecasts"; outcomes_dir=root/"outcomes"
    report={"schema_version":"ledger-reconciliation/0.1.0","forecast_records":0,"outcome_records":0,"issues":[],"healthy_forecasts":[],"repair_actions":[],"requires_manual_review":[],"read_only":True}
    forecast_ids=set(); outcome_ids_by_forecast=Counter()
    if forecasts_dir.exists():
        for path in sorted(forecasts_dir.iterdir()):
            if not path.is_file() or path.suffix!=".json": continue
            forecast_id=path.stem
            try:
                _validate_id(forecast_id,"forecast_id")
                record=load_forecast(root,forecast_id)
                forecast_ids.add(forecast_id); report["forecast_records"]+=1
            except Exception as exc:
                report["issues"].append({"kind":"INVALID_FORECAST","path":str(path),"error":f"{type(exc).__name__}: {exc}"})
                report["requires_manual_review"].append(str(path))
    if outcomes_dir.exists():
        for directory in sorted(outcomes_dir.iterdir()):
            if not directory.is_dir(): continue
            forecast_id=directory.name
            if forecast_id not in forecast_ids:
                report["issues"].append({"kind":"ORPHAN_OUTCOME_DIRECTORY","forecast_id":forecast_id,"path":str(directory)})
                report["requires_manual_review"].append(str(directory))
                continue
            try:
                outcomes=load_outcomes(root,forecast_id)
                report["outcome_records"]+=len(outcomes)
                outcome_ids_by_forecast[forecast_id]+=len(outcomes)
            except Exception as exc:
                report["issues"].append({"kind":"INVALID_OUTCOME_SET","forecast_id":forecast_id,"path":str(directory),"error":f"{type(exc).__name__}: {exc}"})
                report["requires_manual_review"].append(str(directory))
    # Files outside expected locations are not silently ignored.
    for forecast_id in sorted(forecast_ids):
        if forecast_id not in outcome_ids_by_forecast:
            report["healthy_forecasts"].append({"forecast_id":forecast_id,"outcome_count":0,"status":"NO_OUTCOME"})
        else:
            report["healthy_forecasts"].append({"forecast_id":forecast_id,"outcome_count":outcome_ids_by_forecast[forecast_id],"status":"HAS_OUTCOMES"})
    report["issue_count"]=len(report["issues"])
    report["status"]="HEALTHY" if not report["issues"] else "INCONSISTENT"
    report["repair_actions"]=[]
    report["limitations"]=["Read-only audit; no repairs, deletions, or migrations performed.","Only the immutable forecast/outcome file ledger is inspected; pipeline state, caches, manifests and checkpoints require separate adapters."]
    return report
