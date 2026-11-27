"""Provider-neutral TradingView indicator evidence contract; evidence-only, fail-closed validation."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

SCHEMA="indicator-evidence/0.1.0"
KNOWN=("TREND_SURFER_PRO_8_6","AMD","CONTRARIAN_LEVEL_STRENGTH_PRO_V20_FIX")
STATUSES=("OBSERVED","UNAVAILABLE","STALE","INVALID","UNVERIFIED")

def _utc(value):
    if not isinstance(value,str):raise ValueError("timestamp must be ISO string")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None:raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)

def validate_indicator_evidence(record, *, cutoff):
    """Validate a single observable indicator output without inferring proprietary logic."""
    issues=[]
    if not isinstance(record,dict):return {"status":"INVALID","issues":["RECORD_NOT_OBJECT"],"execution_enabled":False}
    cutoff_dt=_utc(cutoff)
    indicator=record.get("indicator_id")
    if indicator not in KNOWN:issues.append("UNKNOWN_INDICATOR_ID")
    required=("symbol","timeframe","indicator_version","observed_at","available_at","source_reference","source_hash","bar_closed","output")
    for key in required:
        if key not in record:issues.append("MISSING_"+key.upper())
    for key in ("observed_at","available_at"):
        if key in record:
            try:
                dt=_utc(record[key])
                if dt>cutoff_dt:issues.append(key.upper()+"_AFTER_CUTOFF")
            except Exception:issues.append("INVALID_"+key.upper())
    if record.get("bar_closed") is not True:issues.append("BAR_NOT_CONFIRMED_CLOSED")
    if not isinstance(record.get("output"),dict):issues.append("OUTPUT_NOT_OBJECT")
    for key in ("symbol","timeframe","indicator_version","source_reference","source_hash"):
        value=record.get(key)
        if not isinstance(value,str) or not value.strip():issues.append("INVALID_"+key.upper())
    if record.get("status","OBSERVED") not in STATUSES:issues.append("INVALID_STATUS")
    # Raw payload is preserved, not interpreted into a directional decision.
    valid=not issues
    canonical=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    return {"schema_version":SCHEMA,"status":"VALID_EVIDENCE" if valid else "INVALID","issues":issues,
            "indicator_id":indicator,"symbol":record.get("symbol"),"timeframe":record.get("timeframe"),
            "available_at":record.get("available_at"),"payload_hash":hashlib.sha256(canonical.encode()).hexdigest(),
            "evidence_only":True,"decision_authority":False,"risk_authority":False,"execution_enabled":False}

def validate_indicator_batch(records, *, cutoff, required_indicators=KNOWN):
    if not isinstance(records,list):raise ValueError("records must be a list")
    validated=[validate_indicator_evidence(r,cutoff=cutoff) for r in records]
    present={r.get("indicator_id") for r in validated if r.get("status")=="VALID_EVIDENCE"}
    missing=sorted(set(required_indicators)-present)
    invalid=sum(r["status"]!="VALID_EVIDENCE" for r in validated)
    status="BLOCKED" if invalid else ("INCOMPLETE" if missing else "REVIEW_ONLY")
    return {"schema_version":SCHEMA,"status":status,"records":validated,"required_indicators":list(required_indicators),
            "valid_indicator_ids":sorted(present),"missing_indicators":missing,"invalid_record_count":invalid,
            "interpretation":"Evidence coverage only; presence or count is not a signal, score, vote or trade permission.",
            "execution_enabled":False}
