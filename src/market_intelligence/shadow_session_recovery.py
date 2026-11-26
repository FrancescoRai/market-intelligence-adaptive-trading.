"""A-319: deterministic recovery assessment for interrupted shadow sessions."""
from __future__ import annotations
from .shadow_session_engine import build_session_review
def assess_recovery(root,*,instrument,session_id,expected_checkpoint_id=None):
 review=build_session_review(root,instrument=instrument,session_id=session_id);events=review["events"];state=review["state_review"]
 blockers=list(state.get("blockers",[]));last=events[-1] if events else None
 if not events:blockers.append("SESSION_EVENT_LOG_EMPTY")
 if state.get("state") in {"CLOSED","ABORTED"}:status="TERMINAL_NO_RESUME"
 elif state.get("state") in {"RUNNING","PAUSED"}:status="RECOVERY_REVIEW_REQUIRED"
 else:status="RECOVERY_BLOCKED"
 if expected_checkpoint_id and not any(e.get("event_id")==expected_checkpoint_id for e in events):blockers.append("EXPECTED_CHECKPOINT_MISSING")
 return {"schema_version":"shadow-session-recovery/0.1.0","instrument":instrument.upper(),"session_id":session_id,"derived_state":state.get("state"),"last_event":last,"status":"BLOCKED" if blockers else status,"blockers":sorted(set(blockers)),"resume_authorized":False,"execution_authorized":False,"limitations":["Recovery is an audit recommendation only; it never resumes a session or trading process.","Event log review cannot prove that all external activity is reconciled."]}
