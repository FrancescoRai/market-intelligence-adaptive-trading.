"""Rule-based taxonomy for structured retrospective shadow decision errors."""
from __future__ import annotations
import hashlib,json
SCHEMA="decision-error-taxonomy/0.1.0"
CATEGORIES={"DIRECTIONAL_MISMATCH","INSUFFICIENT_FOLLOW_THROUGH","INVALIDATION_OR_REVERSAL","DATA_OR_CONTEXT_FAILURE","ABSTENTION_APPROPRIATE","UNCLASSIFIED"}
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def classify_decision_outcome(record):
 if not isinstance(record,dict):raise ValueError("record must be object")
 cls=record.get("classification"); direction=record.get("direction"); align=record.get("alignment"); change=record.get("directional_change_pct")
 reasons=[]
 if cls in {"NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"}:
  category="ABSTENTION_APPROPRIATE" if record.get("abstention_supported") is True else "UNCLASSIFIED"
 elif record.get("data_quality_failure") or record.get("context_failure"):category="DATA_OR_CONTEXT_FAILURE"
 elif align is False:category="DIRECTIONAL_MISMATCH"
 elif align is True and record.get("invalidation_observed"):category="INVALIDATION_OR_REVERSAL"
 elif align is True and record.get("follow_through") is False:category="INSUFFICIENT_FOLLOW_THROUGH"
 else:category="UNCLASSIFIED"
 if record.get("reason_codes"):reasons.extend(str(x) for x in record["reason_codes"])
 return {"schema_version":SCHEMA,"decision_id":record.get("decision_id"),"category":category,"reason_codes":sorted(set(reasons)),"classification_basis":"RULES_ONLY","confidence":None,"performance_claim":False,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}

def classify_batch(records,*,as_of):
 results=[classify_decision_outcome(x) for x in records if isinstance(x,dict) and str(x.get("as_of",""))<=str(as_of)]
 payload={"schema_version":SCHEMA,"as_of":as_of,"record_count":len(results),"records":results,"category_counts":{k:sum(1 for r in results if r["category"]==k) for k in sorted(CATEGORIES)},"limitations":["Rules are preliminary and cannot infer causality or profitability.","Insufficient evidence is labeled UNCLASSIFIED rather than forced.","Requires independently validated outcome fields; no model training." ]}
 payload["taxonomy_hash"]=_hash(payload);return payload
