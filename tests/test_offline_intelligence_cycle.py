from market_intelligence.market_outlook_engine import build_market_outlook

def test_outlook_does_not_claim_probability():
    thesis={"schema_version":"market-thesis-synthesis/0.1.0","instrument":"X","as_of":"2026-01-01T00:00:00Z","thesis_hash":"abc","market_directional_bias":"BULLISH","evidence_quality_class":"LOW","timeframes":[{"timeframe":"H1","direction":"BULLISH","regime":"TREND"}]}
    result=build_market_outlook(thesis,[{"horizon":"short","timeframe":"H1"}])
    assert result["horizons"][0]["probability"] is None
    assert result["execution_authorized"] is False
