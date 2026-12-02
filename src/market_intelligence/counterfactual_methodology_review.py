"""Closed-period counterfactual journal for no-trade days and alternative methodologies."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

ALLOWED_OUTCOMES={"SUPPORTED","INVALIDATED","MIXED","NOT_TESTABLE"}

def _parse(value:str)->datetime:
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None: raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)

def validate_review(review:dict, *, as_of:str)->dict:
    if not isinstance(review,dict): raise ValueError("review must be object")
    cutoff=_parse(as_of)
    end=_parse(review.get("evaluation_end",""))
    frozen=_parse(review.get("information_cutoff",""))
    if frozen>end: raise ValueError("information cutoff must not be after evaluation end")
    if end>cutoff: raise ValueError("cannot review an outcome beyond supplied as_of cutoff")
    if not isinstance(review.get("session_id"),str) or not review["session_id"].strip(): raise ValueError("session_id required")
    if not isinstance(review.get("methodology"),str) or not review["methodology"].strip(): raise ValueError("methodology required")
    outcome=review.get("outcome")
    if outcome not in ALLOWED_OUTCOMES: raise ValueError("invalid outcome")
    observations=review.get("observations")
    if not isinstance(observations,list) or any(not isinstance(item,str) or not item.strip() for item in observations):
        raise ValueError("observations must be non-empty text entries")
    rule_card_id=review.get("rule_card_id")
    evidence_refs=review.get("evidence_refs",[])
    if (not isinstance(evidence_refs,list) or any(not isinstance(ref,str) or not ref.strip() for ref in evidence_refs)
        or len(evidence_refs)!=len(set(evidence_refs))):
        raise ValueError("evidence_refs must contain unique non-empty identifiers")
    if outcome!="NOT_TESTABLE" and (not isinstance(rule_card_id,str) or not rule_card_id.strip() or not evidence_refs or not observations):
        raise ValueError("supported counterfactual outcomes require a frozen rule_card_id, evidence_refs and observations")
    limits=review.get("limits",[])
    if not isinstance(limits,list) or any(not isinstance(item,str) or not item.strip() for item in limits):
        raise ValueError("limits must be non-empty text entries")
    return {"schema_version":"counterfactual-methodology-review/0.1.0","session_id":review["session_id"],
      "methodology":review["methodology"],"rule_card_id":rule_card_id,"evidence_refs":evidence_refs,"information_cutoff":review["information_cutoff"],
      "evaluation_end":review["evaluation_end"],"outcome":review["outcome"],
      "observations":observations,"limits":limits,
      "validated_as_of":as_of,"temporal_integrity":"PASS",
      "grounding_status":"GROUNDED_REVIEW" if outcome!="NOT_TESTABLE" else "NOT_TESTABLE",
      "learning_semantics":"Retrospective evidence journal; referenced evidence is caller-supplied and not independently authenticated; no model weights or strategy rules modified.",
      "execution_authorized":False,"live_trading_enabled":False}
