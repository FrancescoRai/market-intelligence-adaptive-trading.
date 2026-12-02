"""Tests for A404 decision_feedback_bridge; authored, not executed."""
from src.market_intelligence.decision_feedback_bridge import compile_feedback_bridge

def test_basic_contract():
    result = compile_feedback_bridge([],[],as_of='2026-01-01T00:00:00Z')
    assert isinstance(result,dict)
    assert result.get('schema_version')
