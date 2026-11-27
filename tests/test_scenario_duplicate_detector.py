from market_intelligence.scenario_duplicate_detector import detect_duplicates
def test_detects_duplicate_fingerprints():
 r=detect_duplicates([{"scenario_id":"1","timeframe":"H1","direction":"BULLISH","scenario_type":"x","trigger":"t","invalidation":"i"},{"scenario_id":"2","timeframe":"H1","direction":"BULLISH","scenario_type":"x","trigger":"t","invalidation":"i"}])
 assert r["duplicate_count"]==1
