import pytest
from src.market_intelligence.decision_lifecycle_manager import DecisionLifecycleStore
from src.market_intelligence.decision_order_intent_coordinator import coordinate_decision_to_order_intent

def inputs(tmp_path):
 return {"opportunity_assessment":{"as_of":"2026-12-02T10:00:00Z","instrument":"EURUSD","selected_opportunity_id":"op1","opportunities":[{"opportunity_id":"op1","scenario_id":"sc1","classification":"REVIEWABLE","direction":"BUY","blockers":[],"conflicts":[]}]},"decision":{"as_of":"2026-12-02T10:00:00Z","decision_id":"dec1","instrument":"EURUSD","classification":"TRADE_CANDIDATE","selected_scenario_id":"sc1","direction":"BUY"},"consistency_bridge":{"as_of":"2026-12-02T10:00:00Z","status":"CONSISTENT_FOR_REVIEW","execution_authorized":False,"order_submission_allowed":False},"as_of":"2026-12-02T10:00:00Z","intent_id":"intent1","quantity":0.1,"order_type":"MARKET_REVIEW","decision_lifecycle_path":str(tmp_path/"decisions.db"),"order_intent_store_path":str(tmp_path/"orders.db"),"operator_actor":"operator"}
def test_decision_review_creates_durable_intent_and_is_idempotent(tmp_path):
 x=inputs(tmp_path);first=coordinate_decision_to_order_intent(**x);second=coordinate_decision_to_order_intent(**x)
 assert first["status"]=="PERSISTED" and second["status"]=="IDEMPOTENT"
 assert first["intent_status"]=="DRAFT" and first["policy"]["live_trading_enabled"] is False
def test_closed_decision_cannot_create_new_intent(tmp_path):
 x=inputs(tmp_path);store=DecisionLifecycleStore(x["decision_lifecycle_path"])
 store.initialize("dec1",at=x["as_of"],actor="operator",reason="init",payload={"instrument":"EURUSD","scenario_id":"sc1"})
 store.transition("dec1",event_type="CANCEL",at="2026-12-02T10:01:00Z",actor="operator",reason="cancel",expected_version=1)
 result=coordinate_decision_to_order_intent(**x)
 assert result["status"]=="BLOCKED" and result["reason"]=="DECISION_LIFECYCLE_NOT_OPEN"
def test_cutoff_mismatch_blocks_before_persistence(tmp_path):
 x=inputs(tmp_path);x["decision"]["as_of"]="2026-12-02T10:02:00Z"
 with pytest.raises(ValueError,match="cutoff mismatch"):coordinate_decision_to_order_intent(**x)
