import pytest
from src.market_intelligence.offline_order_intent import create_intent,transition_intent
from src.market_intelligence.offline_order_intent_integrity import validate_intent_snapshot
def _draft():return create_intent(intent_id="x1",instrument="EURUSD",side="SELL",created_at="2026-12-01T10:00:00Z",decision_id="d",scenario_id="s",order_type="MARKET_REVIEW",quantity=0.1)
def test_valid_snapshot_and_transition_chain():
 x=_draft();x=transition_intent(x,to_status="REVIEWED",at="2026-12-01T10:01:00Z",reason="review")
 r=validate_intent_snapshot(x,as_of="2026-12-01T10:02:00Z")
 assert r["valid"] and r["history_event_count"]==2
def test_corrupt_hash_and_state_detected():
 x=_draft();x["quantity"]=1
 r=validate_intent_snapshot(x,as_of="2026-12-01T10:02:00Z")
 assert not r["valid"] and "INTENT_HASH_INVALID" in r["errors"]
def test_future_cutoff_and_flag_detected():
 x=_draft();x["broker_submission_allowed"]=True
 r=validate_intent_snapshot(x,as_of="2026-12-01T09:00:00Z")
 assert not r["valid"] and "INTENT_AFTER_CUTOFF" in r["errors"] and "BROKER_SUBMISSION_FLAG_NOT_FALSE" in r["errors"]
