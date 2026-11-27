import pytest
from market_intelligence.decision_memory_review import review_decision_memory

def test_decision_memory_review_counts_empty_ledger(tmp_path):
    result=review_decision_memory(root=tmp_path)
    assert result["decision_count"]==0
    assert result["no_trade_session_count"]==0
    assert result["decisions_without_forecast_refs"]==0
    assert result["review_hash"]
    assert result["execution_authorized"] is False
