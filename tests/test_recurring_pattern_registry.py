"""A411 smoke-contract tests (not executed)."""
from src.market_intelligence.recurring_pattern_registry import aggregate_pattern_observations
def test_contract():
 result=aggregate_pattern_observations([],cutoff='2026-01-01')
 assert isinstance(result,dict)
 assert result.get('schema_version')
