"""Tests for A409 decision_traceability_index; authored, not executed."""
from src.market_intelligence.decision_traceability_index import build_decision_traceability_index

def test_basic_contract():
    result = build_decision_traceability_index([],cutoff='2026-01-01T00:00:00Z')
    assert isinstance(result,dict)
    assert result.get('schema_version')
