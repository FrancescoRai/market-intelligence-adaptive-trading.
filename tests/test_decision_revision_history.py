"""Tests for A405 decision_revision_history; authored, not executed."""
from src.market_intelligence.decision_revision_history import compare_decision_revisions

def test_basic_contract():
 result = compare_decision_revisions([])
 assert isinstance(result,dict)
 assert result.get('schema_version')
