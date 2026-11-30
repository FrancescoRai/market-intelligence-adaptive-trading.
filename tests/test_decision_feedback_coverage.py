"""A414 metric regressions are authored but not executed."""
from src.market_intelligence.decision_feedback_coverage import summarize_feedback_coverage

def test_coverage_counts_links_pending_and_blocked_without_perf_claims():
    packet={"as_of":"2026-01-01T00:00:00Z","instrument":"XAUUSD","status":"AVAILABLE","decisions":[
      {"decision_id":"d1","decision_type":"NO_TRADE","forecast_links":[{"forecast_id":"f1","status":"OUTCOME_PENDING","outcomes":[]},{"forecast_id":"f2","status":"FORECAST_MISSING_OR_NOT_VISIBLE","outcomes":[]}]}]}
    result=summarize_feedback_coverage(packet)
    assert result["decision_count"]==1
    assert result["visible_linked_forecast_count"]==1
    assert result["pending_reference_count"]==1
    assert result["blocked_reference_count"]==1
    assert result["learning_enabled"] is False
    assert "P&L" in result["interpretation"]
