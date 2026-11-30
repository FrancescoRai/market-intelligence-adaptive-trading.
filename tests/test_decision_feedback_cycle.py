"""A412 regression fixtures. These tests are authored but not executed."""
from src.market_intelligence.decision_feedback_cycle import compile_decision_feedback_cycle

def fixture():
    decisions=[{"decision_id":"d1","decision_at":"2026-01-01T10:00:00Z","information_cutoff":"2026-01-01T10:00:00Z","decision_type":"WATCH","instrument":"XAUUSD","forecast_refs":[{"forecast_id":"f1"}]}]
    forecasts=[{"forecast_id":"f1","issued_at":"2026-01-01T09:59:00Z","horizon":"1h","timeframe":"M15"}]
    outcomes=[{"outcome_id":"o1","forecast_id":"f1","observed_at":"2026-01-01T11:00:00Z","outcome_status":"CONDITION_MET"}]
    return decisions,forecasts,outcomes

def test_links_visible_explicitly_and_cutoff_safe():
    d,f,o=fixture()
    result=compile_decision_feedback_cycle(decisions=d,forecasts=f,outcomes=o,as_of="2026-01-01T12:00:00Z")
    assert result["linked_forecast_count"]==1
    assert result["linked_outcome_count"]==1
    assert result["decisions"][0]["forecast_links"][0]["status"]=="OUTCOMES_LINKED"

def test_future_outcome_excluded_at_cutoff():
    d,f,o=fixture()
    result=compile_decision_feedback_cycle(decisions=d,forecasts=f,outcomes=o,as_of="2026-01-01T10:30:00Z")
    assert result["linked_outcome_count"]==0

def test_forecast_after_decision_cutoff_blocked():
    d,f,o=fixture()
    f[0]["issued_at"]="2026-01-01T10:01:00Z"
    result=compile_decision_feedback_cycle(decisions=d,forecasts=f,outcomes=o,as_of="2026-01-01T12:00:00Z")
    assert "FORECAST_AFTER_DECISION_CUTOFF" in result["issues"]

def test_future_decisions_not_visible_and_execution_disabled():
    d,f,o=fixture()
    d[0]["decision_at"]="2026-01-01T13:00:00Z"
    result=compile_decision_feedback_cycle(decisions=d,forecasts=f,outcomes=o,as_of="2026-01-01T12:00:00Z")
    assert result["decision_count"]==0
    assert result["execution_authorized"] is False
    assert result["live_trading_enabled"] is False


def test_outcome_evaluation_after_cutoff_is_not_visible():
    d,f,o=fixture()
    o[0]["evaluated_at"]="2026-01-01T12:00:00Z"
    result=compile_decision_feedback_cycle(decisions=d,forecasts=f,outcomes=o,as_of="2026-01-01T11:30:00Z")
    assert result["linked_outcome_count"]==0
    assert "OUTCOME_EVALUATION_AFTER_CUTOFF" in result["issues"]
