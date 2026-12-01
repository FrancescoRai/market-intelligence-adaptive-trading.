import pytest
from src.market_intelligence.offline_order_intent import create_intent,transition_intent,OrderIntentError
def _intent():return create_intent(intent_id="i1",instrument="xauusd",side="BUY",created_at="2026-12-01T10:00:00Z",decision_id="d1",scenario_id="s1",order_type="LIMIT_REVIEW",quantity="0.01",limit_price="2000")
def test_intent_trace_and_offline_flags():
 x=_intent();assert x["instrument"]=="XAUUSD" and x["execution_authorized"] is False
 y=transition_intent(x,to_status="REVIEWED",at="2026-12-01T10:01:00Z",reason="reviewed")
 assert y["status"]=="REVIEWED" and y["version"]==2
def test_invalid_transitions_and_reason():
 with pytest.raises(OrderIntentError):transition_intent(_intent(),to_status="PAPER_FILLED",at="2026-12-01T10:01:00Z",reason="x")
 with pytest.raises(OrderIntentError):transition_intent(_intent(),to_status="REVIEWED",at="2026-12-01T10:01:00Z",reason="")
def test_invalid_quantity_or_missing_limit():
 with pytest.raises(OrderIntentError):create_intent(intent_id="i",instrument="x",side="BUY",created_at="2026-12-01T10:00:00Z",decision_id="d",scenario_id="s",order_type="LIMIT_REVIEW",quantity=0)
 with pytest.raises(OrderIntentError):create_intent(intent_id="i",instrument="x",side="BUY",created_at="2026-12-01T10:00:00Z",decision_id="d",scenario_id="s",order_type="LIMIT_REVIEW",quantity=1)
