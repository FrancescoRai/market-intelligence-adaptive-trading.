from market_intelligence.market_outlook_engine import build_market_outlook

def test_outlook_does_not_invent_probabilities():
 thesis={"schema_version":"market-thesis-synthesis/0.1.0","instrument":"EURUSD","as_of":"2026-01-01T10:00:00Z","market_directional_bias":"BULLISH","evidence_quality_class":"MIXED_EVIDENCE","timeframes":[{"timeframe":"H4","direction":"BULLISH","regime":"TREND","observation":{"close":1.2}}],"thesis_hash":"abc"}
 out=build_market_outlook(thesis,[{"horizon":"swing","timeframe":"H4","monitor_conditions":[],"invalidation_conditions":[]}])
 card=out["horizons"][0]
 assert card["directional_state"]=="BULLISH"
 assert card["probability"] is None and card["price_target"] is None
 assert out["execution_authorized"] is False

def test_missing_horizon_evidence_remains_unknown():
 thesis={"schema_version":"market-thesis-synthesis/0.1.0","instrument":"EURUSD","as_of":"2026-01-01T10:00:00Z","market_directional_bias":"UNKNOWN","evidence_quality_class":"INSUFFICIENT","timeframes":[],"thesis_hash":"abc"}
 out=build_market_outlook(thesis,[{"horizon":"intraday","timeframe":"M15"}])
 assert out["horizons"][0]["directional_state"]=="UNKNOWN"
