"""Causal provenance envelope linking assessments, scenarios and evidence."""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone

class CandidateProvenanceError(ValueError):
    pass

def _dt(value, label):
    if not isinstance(value, str):
        raise CandidateProvenanceError(f"{label} must be ISO string")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CandidateProvenanceError(f"invalid {label}") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise CandidateProvenanceError(f"{label} timezone required")
    return result.astimezone(timezone.utc)

def build_candidate_provenance(*, assessment, scenario, evidence_refs, recorded_at):
    if not isinstance(assessment, dict) or assessment.get("classification") not in {"ASSESSMENT_READY_FOR_RISK_REVIEW", "READY"}:
        raise CandidateProvenanceError("assessment not eligible")
    for field in ("assessment_id", "input_hash", "scenario_id", "instrument", "as_of"):
        if not isinstance(assessment.get(field), str) or not assessment[field].strip():
            raise CandidateProvenanceError(f"assessment {field} required")
    if not isinstance(scenario, dict) or scenario.get("scenario_id") != assessment["scenario_id"]:
        raise CandidateProvenanceError("scenario/assessment linkage mismatch")
    cutoff = _dt(assessment["as_of"], "assessment as_of")
    recorded = _dt(recorded_at, "recorded_at")
    if recorded < cutoff:
        raise CandidateProvenanceError("recorded_at precedes assessment cutoff")
    if not isinstance(evidence_refs, list):
        raise CandidateProvenanceError("evidence_refs must be list")
    refs, ids = [], set()
    for ref in evidence_refs:
        if not isinstance(ref, dict) or not isinstance(ref.get("ref_id"), str) or not ref["ref_id"].strip():
            raise CandidateProvenanceError("invalid evidence ref")
        if ref["ref_id"] in ids:
            raise CandidateProvenanceError("duplicate evidence ref")
        ids.add(ref["ref_id"])
        available = _dt(ref.get("available_at"), "evidence available_at")
        if available > cutoff:
            raise CandidateProvenanceError("future evidence")
        refs.append(dict(ref))
    refs.sort(key=lambda x: x["ref_id"])
    payload = {"schema":"candidate-provenance/0.2","instrument":assessment["instrument"].strip().upper(),
        "assessment_id":assessment["assessment_id"],"assessment_input_hash":assessment["input_hash"],
        "scenario_id":scenario["scenario_id"],"scenario_status":scenario.get("status"),
        "as_of":cutoff.isoformat(),"recorded_at":recorded.isoformat(),"evidence_refs":refs,
        "risk_review":"NOT_PERFORMED","paper_only":True,"trading_authorized":False}
    raw=json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False)
    payload["provenance_hash"]=hashlib.sha256(raw.encode()).hexdigest()
    return payload
