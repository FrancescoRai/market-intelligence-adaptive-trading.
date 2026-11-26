"""Audit explicit forecast metadata coverage and shape; no retrospective inference."""
from __future__ import annotations

from collections import Counter
from .forecast_ledger import list_forecasts


def audit_forecast_metadata(root, *, instrument=None):
    records = [f for f in list_forecasts(root)
               if instrument is None or f["instrument"].upper() == instrument.strip().upper()]
    forecast_records = [f for f in records if f.get("record_type") == "FORECAST"]
    no_trade = [f for f in records if f.get("record_type") == "NO_TRADE"]
    missing_methodology = []
    missing_context = []
    malformed_context = []
    missing_model = []
    missing_timeframe = []
    method_inventory = Counter()
    label_inventory = Counter()
    for record in forecast_records:
        methods = record.get("methodology_versions")
        if not isinstance(methods, (dict, list)) or not methods:
            missing_methodology.append(record["forecast_id"])
        else:
            for name in methods if isinstance(methods, list) else methods.keys():
                method_inventory[str(name)] += 1
        labels = record.get("context_labels")
        if labels is None or labels == {} or labels == []:
            missing_context.append(record["forecast_id"])
        elif not isinstance(labels, (dict, list)):
            malformed_context.append(record["forecast_id"])
        else:
            if isinstance(labels, dict):
                for key in labels:
                    label_inventory[str(key)] += 1
            else:
                for label in labels:
                    label_inventory[str(label)] += 1
        if not isinstance(record.get("model_version"), str) or not record["model_version"].strip():
            missing_model.append(record["forecast_id"])
        if not isinstance(record.get("timeframe"), str) or not record["timeframe"].strip():
            missing_timeframe.append(record["forecast_id"])
    count=len(forecast_records)
    return {"schema_version":"forecast-metadata-quality-audit/0.1.0",
        "filters":{"instrument":instrument},"forecast_count":count,"no_trade_count":len(no_trade),
        "coverage":{"methodology_metadata":(count-len(missing_methodology))/count if count else None,
            "context_labels":(count-len(missing_context)-len(malformed_context))/count if count else None,
            "model_version":(count-len(missing_model))/count if count else None,
            "timeframe":(count-len(missing_timeframe))/count if count else None},
        "missing_methodology_ids":missing_methodology,"missing_context_ids":missing_context,
        "malformed_context_ids":malformed_context,"missing_model_version_ids":missing_model,
        "missing_timeframe_ids":missing_timeframe,"methodology_inventory":dict(sorted(method_inventory.items())),
        "context_label_key_inventory":dict(sorted(label_inventory.items())),
        "status":"ISSUES_FOUND" if any((missing_methodology,missing_context,malformed_context,missing_model,missing_timeframe)) else "CLEAN",
        "limitations":["Coverage is based on explicit stored metadata only; missing labels are not inferred.",
        "Inventory counts are not methodology performance scores or causal evidence.",
        "NO_TRADE records are counted separately and excluded from metadata coverage denominators.",
        "Read-only audit; no record repair or execution."]}
