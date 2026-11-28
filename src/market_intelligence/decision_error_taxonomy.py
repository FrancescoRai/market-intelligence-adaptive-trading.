"""Rule-based, cutoff-correct retrospective decision outcome taxonomy."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCHEMA="decision-error-taxonomy/0.2.0"
CATEGORIES={"DIRECTIONAL_MISMATCH","INSUFFICIENT_FOLLOW_THROUGH","INVALIDATION_OR_REVERSAL","DATA_OR_CONTEXT_FAILURE","ABSTENTION_APPROPRIATE","UNCLASSIFIED"}


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timezone-aware timestamp required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def classify_decision_outcome(record):
    if not isinstance(record,dict):
        raise ValueError("record must be object")
    cls=record.get("classification")
    align=record.get("alignment")
    reasons=sorted(set(str(x) for x in (record.get("reason_codes") or []) if x is not None))
    if cls in {"NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"}:
        category="ABSTENTION_APPROPRIATE" if record.get("abstention_supported") is True else "UNCLASSIFIED"
    elif record.get("data_quality_failure") or record.get("context_failure"):
        category="DATA_OR_CONTEXT_FAILURE"
    elif record.get("invalidation_observed") is True:
        category="INVALIDATION_OR_REVERSAL"
    elif align is False:
        category="DIRECTIONAL_MISMATCH"
    elif align is True and record.get("follow_through") is False:
        category="INSUFFICIENT_FOLLOW_THROUGH"
    else:
        category="UNCLASSIFIED"
    return {"schema_version":SCHEMA,"decision_id":record.get("decision_id"),"category":category,
            "reason_codes":reasons,"classification_basis":"RULES_ONLY","confidence":None,
            "performance_claim":False,"execution_authorized":False,
            "order_submission_allowed":False,"live_trading_enabled":False}


def classify_batch(records,*,as_of):
    cutoff=_utc(as_of);results=[];skipped=[]
    for row in records or []:
        if not isinstance(row,dict):
            skipped.append({"reason":"RECORD_NOT_OBJECT"});continue
        stamp=row.get("observed_at") or row.get("as_of")
        try: observed=_utc(stamp)
        except (TypeError,ValueError):
            skipped.append({"decision_id":row.get("decision_id"),"reason":"INVALID_TIMESTAMP"});continue
        if observed>cutoff:
            skipped.append({"decision_id":row.get("decision_id"),"reason":"AFTER_CUTOFF"});continue
        results.append(classify_decision_outcome(row))
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"record_count":len(results),
             "records":results,"skipped":skipped,
             "category_counts":{key:sum(1 for row in results if row["category"]==key) for key in sorted(CATEGORIES)},
             "limitations":["Rules are preliminary and cannot infer causality or profitability.",
             "Insufficient evidence is labeled UNCLASSIFIED rather than forced.","Requires independently validated outcome fields; no model training."]}
    payload["taxonomy_hash"]=_hash(payload);return payload
