from market_intelligence.scenario_prioritization_engine import prioritize_scenarios

def test_prioritize_match_and_conflict_penalty():
    c={"schema_version":"conditional-scenarios/0.1.0","instrument":"X","as_of":"2026-01-01T00:00:00Z","bundle_hash":"c","candidates":[{"scenario_id":"b","direction":"BULLISH","scenario_type":"BREAKOUT","status":"CONDITIONAL_ONLY","regime":"TREND"},{"scenario_id":"s","direction":"BEARISH","scenario_type":"BREAKDOWN","status":"CONDITIONAL_ONLY","regime":"RANGE"}]}
    e={"schema_version":"market-evidence/0.1.0","as_of":"2026-01-01T00:00:00Z","directional_bias":"BULLISH","directional_evidence_score":0.5,"evidence_hash":"e","timeframes":[{"status":"AVAILABLE","score":0.4,"factor_conflict":False},{"status":"AVAILABLE","score":0.3,"factor_conflict":False},{"status":"AVAILABLE","score":0.2,"factor_conflict":True}]}
    out=prioritize_scenarios(c,e)
    assert out["ranked_scenarios"][0]["scenario_id"]=="b"
    assert out["ranked_scenarios"][0]["probability"] is None
    assert out["execution_authorized"] is False

def test_reject_future_sources():
    c={"schema_version":"conditional-scenarios/0.1.0","instrument":"X","as_of":"2026-01-02T00:00:00Z","bundle_hash":"c","candidates":[]}
    e={"schema_version":"market-evidence/0.1.0","as_of":"2026-01-01T00:00:00Z","directional_bias":"UNKNOWN","directional_evidence_score":0,"evidence_hash":"e","timeframes":[]}
    import pytest
    with pytest.raises(ValueError):prioritize_scenarios(c,e,as_of="2026-01-01T00:00:00Z")
