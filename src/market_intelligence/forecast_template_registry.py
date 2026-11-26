"""Versioned local forecast template registry with explicit validation."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

_REQUIRED=("model_version","timeframe","horizon_minutes","statement","trigger","invalidation","evaluation")

def validate_template(template: Any) -> dict:
    if not isinstance(template,dict): raise ValueError("template must be object")
    missing=[key for key in _REQUIRED if key not in template]
    if missing: raise ValueError("template missing required fields: "+", ".join(missing))
    for key in ("model_version","timeframe","statement"):
        if not isinstance(template.get(key),str) or not template[key].strip(): raise ValueError(f"{key} must be non-empty string")
    if not isinstance(template["horizon_minutes"],int) or isinstance(template["horizon_minutes"],bool) or template["horizon_minutes"]<=0: raise ValueError("horizon_minutes must be positive integer")
    if not template.get("trigger") or not template.get("invalidation"): raise ValueError("trigger and invalidation must be explicit")
    evaluation=template["evaluation"]
    if not isinstance(evaluation,dict) or evaluation.get("schema_version")!="forecast-evaluation/0.1.0": raise ValueError("unsupported evaluation definition")
    if evaluation.get("metric")!="closed_bar_threshold" or evaluation.get("field")!="close" or evaluation.get("operator") not in {"gt","gte","lt","lte","eq"}: raise ValueError("evaluation definition invalid")
    if not isinstance(evaluation.get("threshold"),(int,float)) or isinstance(evaluation.get("threshold"),bool): raise ValueError("evaluation threshold must be numeric")
    return dict(template)

def load_registry(path: str|Path) -> dict:
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data,dict) or data.get("schema_version")!="forecast-template-registry/0.1.0" or not isinstance(data.get("templates"),list): raise ValueError("invalid registry schema")
    seen=set(); entries=[]
    for entry in data["templates"]:
        if not isinstance(entry,dict) or not isinstance(entry.get("template_id"),str) or not entry["template_id"].strip(): raise ValueError("registry entry template_id missing")
        if entry["template_id"] in seen: raise ValueError("duplicate template_id")
        seen.add(entry["template_id"])
        validate_template(entry.get("template"))
        entries.append(entry)
    return {"schema_version":data["schema_version"],"templates":entries}

def resolve_template(registry:dict, template_id:str, *, instrument:str|None=None, timeframe:str|None=None) -> dict:
    matches=[e for e in registry["templates"] if e["template_id"]==template_id]
    if len(matches)!=1: raise ValueError("template_id not found")
    template=validate_template(matches[0]["template"])
    if instrument and matches[0].get("instrument") not in (None,instrument): raise ValueError("template instrument mismatch")
    if timeframe and template["timeframe"].strip().upper()!=timeframe.strip().upper(): raise ValueError("template timeframe mismatch")
    return template
