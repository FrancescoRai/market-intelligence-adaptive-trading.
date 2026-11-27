"""A413 smoke-contract tests (not executed)."""
from src.market_intelligence.adaptive_research_candidates import compile_adaptive_research_candidates
def test_contract():
 result=compile_adaptive_research_candidates([],minimum_samples=30)
 assert isinstance(result,dict)
 assert result.get('schema_version')
