"""Descriptive feedback summaries with timezone-safe outcome eligibility."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib,json
from collections import defaultdict

SCHEMA="decision-feedback-summary/0.4.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def summarize_decision_feedback(records,*,as_of):
    cutoff=_utc(as_of);groups=defaultdict(lambda:{"count":0,"aligned":0,"mature":0,"immature":0,"unclassified":0})
    skipped=[]
    for record in records or []:
        if not isinstance(record,dict):continue
        try:
            decision_at=_utc(record.get("decision_as_of") or record.get("as_of"))
            observed_at=_utc(record.get("observed_at")) if record.get("status")=="MATURE" else None
        except (TypeError,ValueError):
            skipped.append({"decision_id":record.get("decision_id"),"reason":"INVALID_TIMESTAMP"});continue
        if decision_at>cutoff or (observed_at is not None and observed_at>cutoff):
            skipped.append({"decision_id":record.get("decision_id"),"reason":"AFTER_CUTOFF"});continue
        key=(str(record.get("market_classification") or record.get("classification") or "UNKNOWN"),
             str(record.get("classification","UNKNOWN")),str(record.get("timeframe","UNKNOWN")),
             str(record.get("regime","UNKNOWN")),str(record.get("risk_assessment_status","UNKNOWN")))
        group=groups[key];group["count"]+=1
        if record.get("status")=="MATURE":
            group["mature"]+=1
            if record.get("alignment") is True:group["aligned"]+=1
            elif not isinstance(record.get("alignment"),bool):group["unclassified"]+=1
        else:
            group["unclassified"]+=1
            if record.get("status")=="IMMATURE":group["immature"]+=1
    rows=[]
    for key,values in sorted(groups.items()):
        rows.append({"market_classification":key[0],"decision_disposition":key[1],
            "timeframe":key[2],"regime":key[3],"risk_assessment_status":key[4],**values,
            "alignment_rate":values["aligned"]/values["mature"] if values["mature"] else None})
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"group_count":len(rows),
        "groups":rows,"skipped":skipped,"interpretation":"DESCRIPTIVE_NOT_PREDICTIVE",
        "limitations":["Observational cohort summary; selection and dependence bias remain.",
        "Market classification and risk-constrained disposition are reported separately.",
        "Immature records are retained and are not counted as mature failures.",
        "No calibrated forecasts or profitability inference."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["summary_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
