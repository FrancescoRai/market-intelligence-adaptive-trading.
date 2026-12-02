"""Read-only runtime wiring for externally observed indicator evidence.

This adapter preserves provider payloads for review. It does not interpret
indicator fields or feed them into scenario, decision, risk, or execution gates.
"""
from __future__ import annotations

from .indicator_evidence_contract import KNOWN, validate_indicator_evidence


def build_runtime_indicator_evidence(records, *, symbol: str, timeframes: tuple[str, ...], as_of: str):
    if records is None:
        return {"schema_version":"runtime-indicator-evidence/0.1.0","status":"NOT_CONFIGURED",
            "observations":[],"rejected_observations":[],"valid_indicator_ids":[],"missing_indicators":list(KNOWN),
            "decision_authority":False,"risk_authority":False,"execution_enabled":False}
    if not isinstance(records,list):
        raise ValueError("indicator evidence records must be a list")
    observations=[];rejected=[];valid_ids=set();seen_ids=set();invalid=0
    for record in records:
        try:
            validation=validate_indicator_evidence(record,cutoff=as_of)
        except (TypeError,ValueError,OverflowError):
            validation={"status":"INVALID","issues":["RECORD_NOT_STRICT_JSON"]}
        issues=list(validation.get("issues",[]))
        if validation.get("status")=="VALID_EVIDENCE":
            if str(record.get("symbol","")).strip().upper()!=symbol.strip().upper():issues.append("SYMBOL_MISMATCH")
            if str(record.get("timeframe","")).strip().upper() not in timeframes:issues.append("TIMEFRAME_NOT_IN_RUNTIME_CYCLE")
            indicator_id=validation.get("indicator_id")
            if indicator_id in seen_ids:issues.append("DUPLICATE_INDICATOR_ID")
            seen_ids.add(indicator_id)
        if issues:
            invalid+=1
            validation={**validation,"status":"INVALID","issues":sorted(set(issues))}
            rejected_row={"validation":validation}
            try:
                import json
                json.dumps(record,allow_nan=False)
                rejected_row["source_observation"]=record
            except (TypeError,ValueError):
                pass
            rejected.append(rejected_row)
        else:
            valid_ids.add(validation["indicator_id"])
            observations.append({"validation":validation,"source_observation":record})
    missing=sorted(set(KNOWN)-valid_ids)
    status="BLOCKED" if invalid else "INCOMPLETE" if missing else "REVIEW_ONLY"
    return {"schema_version":"runtime-indicator-evidence/0.1.0","status":status,
        "observations":observations,"rejected_observations":rejected,"invalid_record_count":invalid,"valid_indicator_ids":sorted(valid_ids),
        "missing_indicators":missing,"interpretation":"Raw provider observations for human review; no semantic mapping or vote.",
        "decision_authority":False,"risk_authority":False,"execution_enabled":False}
