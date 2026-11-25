"""Explicitly supervised transition into paper tracking (never broker execution)."""
from __future__ import annotations
from .candidate_lifecycle import CandidateStore, CandidateLifecycleError

class PaperActivationError(ValueError): pass

def activate_candidate_for_paper(*,store,candidate_id,at,operator_reviewed,reason):
    if not isinstance(store,CandidateStore): raise PaperActivationError("CandidateStore required")
    if operator_reviewed is not True: raise PaperActivationError("explicit operator review required")
    candidate=store.get(candidate_id)
    if not candidate: raise PaperActivationError("candidate not found")
    if candidate["status"]!="READY_FOR_PAPER": raise PaperActivationError("candidate must be READY_FOR_PAPER")
    payload=candidate.get("payload",{})
    provenance=payload.get("provenance") if isinstance(payload,dict) else None
    if not isinstance(provenance,dict) or provenance.get("paper_only") is not True or provenance.get("trading_authorized") is not False:
        raise PaperActivationError("paper-only provenance safeguards missing")
    try:
        result=store.transition(candidate_id=candidate_id,to_status="PAPER_ACTIVE",at=at,reason=reason)
    except CandidateLifecycleError as exc: raise PaperActivationError(str(exc)) from exc
    result["paper_tracking_only"]=True
    result["trading_authorized"]=False
    return result
