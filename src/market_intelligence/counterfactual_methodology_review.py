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
    if not review.get("session_id"): raise ValueError("session_id required")
    if not review.get("methodology"): raise ValueError("methodology required")
    if review.get("outcome") not in ALLOWED_OUTCOMES: raise ValueError("invalid outcome")
    if not isinstance(review.get("observations"),list): raise ValueError("observations must be list")
    return {"schema_version":"counterfactual-methodology-review/0.1.0","session_id":review["session_id"],
      "methodology":review["methodology"],"information_cutoff":review["information_cutoff"],
      "evaluation_end":review["evaluation_end"],"outcome":review["outcome"],
      "observations":review["observations"],"limits":review.get("limits",[]),
      "validated_as_of":as_of,"temporal_integrity":"PASS",
      "learning_semantics":"Retrospective evidence journal; no model weights or strategy rules modified.",
      "execution_authorized":False,"live_trading_enabled":False}
