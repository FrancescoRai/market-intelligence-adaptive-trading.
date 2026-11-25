"""Provenance envelope linking assessments, scenarios and evidence to candidates."""
from __future__ import annotations
import hashlib,json
from datetime import datetime
class CandidateProvenanceError(ValueError):pass

def build_candidate_provenance(*,assessment,scenario,evidence_refs,recorded_at):
 if not isinstance(assessment,dict) or assessment.get("classification") not in {"ASSESSMENT_READY_FOR_RISK_REVIEW","READY"}:raise CandidateProvenanceError("assessment not eligible")
 if not isinstance(scenario,dict) or scenario.get("scenario_id")!=assessment.get("scenario_id"):raise CandidateProvenanceError("scenario/assessment linkage mismatch")
 if not isinstance(evidence_refs,list):raise CandidateProvenanceError("evidence_refs must be list")
 try:dt=datetime.fromisoformat(recorded_at.replace("Z","+00:00"))
 except Exception as e:raise CandidateProvenanceError("invalid recorded_at") from e
 if dt.tzinfo is None:raise CandidateProvenanceError("timestamp timezone required")
 cutoff=datetime.fromisoformat(assessment["as_of"].replace("Z","+00:00"))
 ids=set()
 for ref in evidence_refs:
  if not isinstance(ref,dict) or not isinstance(ref.get("ref_id"),str) or not ref["ref_id"]:raise CandidateProvenanceError("invalid evidence ref")
  if ref["ref_id"] in ids:raise CandidateProvenanceError("duplicate evidence ref")
  ids.add(ref["ref_id"])
  try:avail=datetime.fromisoformat(ref["available_at"].replace("Z","+00:00"))
  except Exception as e:raise CandidateProvenanceError("invalid evidence availability") from e
  if avail.tzinfo is None or avail>cutoff:raise CandidateProvenanceError("future or naive evidence")
 payload={"schema":"candidate-provenance/0.1","instrument":assessment["instrument"],"assessment_id":assessment["assessment_id"],"assessment_input_hash":assessment["input_hash"],"scenario_id":scenario["scenario_id"],"scenario_status":scenario.get("status"),"as_of":assessment["as_of"],"recorded_at":dt.isoformat(),"evidence_refs":sorted(evidence_refs,key=lambda x:x["ref_id"]),"risk_review":"NOT_PERFORMED","paper_only":True,"trading_authorized":False}
 raw=json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False)
 payload["provenance_hash"]=hashlib.sha256(raw.encode()).hexdigest()
 return payload
