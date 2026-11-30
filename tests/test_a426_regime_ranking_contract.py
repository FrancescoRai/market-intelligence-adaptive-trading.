"""A426 regime-aware ranking contracts; not executed."""
from market_intelligence.scenario_ranking_engine import rank_conditional_scenarios

def test_ranker_stays_non_authorizing():
    bundle={"schema_version":"conditional-scenarios/0.1.0","as_of":"2026-01-01T00:00:00Z","candidates":[]}
    r=rank_conditional_scenarios(bundle,as_of="2026-01-01T00:00:00Z")
    assert r["execution_authorized"] is False
