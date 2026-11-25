"""Create lifecycle candidates from validated provenance envelopes."""
from __future__ import annotations
import json
from .candidate_lifecycle import CandidateStore, CandidateLifecycleError

class CandidateProvenanceIntegrationError(ValueError):
    pass

def create_candidate_from_provenance(*, store, candidate_id, provenance, created_at=None, metadata=None):
    if not isinstance(store, CandidateStore):
        raise CandidateProvenanceIntegrationError("CandidateStore required")
    if not isinstance(provenance, dict) or provenance.get("schema") != "candidate-provenance/0.2":
        raise CandidateProvenanceIntegrationError("validated provenance v0.2 required")
    if provenance.get("risk_review") != "NOT_PERFORMED" or provenance.get("paper_only") is not True or provenance.get("trading_authorized") is not False:
        raise CandidateProvenanceIntegrationError("provenance safety flags invalid")
    required=("instrument","assessment_id","scenario_id","as_of","recorded_at","provenance_hash")
    if any(not isinstance(provenance.get(k),str) or not provenance[k] for k in required):
        raise CandidateProvenanceIntegrationError("provenance fields incomplete")
    timestamp=created_at or provenance["recorded_at"]
    body={"provenance":provenance,"metadata":metadata or {},"workflow":"PAPER_REVIEW_ONLY","trading_authorized":False}
    try:
        return store.create(candidate_id=candidate_id,instrument=provenance["instrument"],created_at=timestamp,payload=body)
    except CandidateLifecycleError as exc:
        raise CandidateProvenanceIntegrationError(str(exc)) from exc
