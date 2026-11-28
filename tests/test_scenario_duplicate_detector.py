from market_intelligence.scenario_duplicate_detector import detect_duplicates
def test_detects_duplicate_fingerprints():
 r=detect_duplicates([{"scenario_id":"1","timeframe":"H1","direction":"BULLISH","scenario_type":"x","trigger":"t","invalidation":"i"},{"scenario_id":"2","timeframe":"H1","direction":"BULLISH","scenario_type":"x","trigger":"t","invalidation":"i"}])
 assert r["duplicate_count"]==1


def test_duplicate_detector_skips_non_finite_fingerprint_and_continues():
    rows=[
        {"scenario_id":"bad","instrument":"EURUSD","timeframe":"H1","direction":"BULLISH","scenario_type":"BREAKOUT","trigger":{"level":float("nan")},"invalidation":None},
        {"scenario_id":"good-a","instrument":"EURUSD","timeframe":"H1","direction":"BULLISH","scenario_type":"BREAKOUT","trigger":{"level":1.1},"invalidation":{"level":1.0}},
        {"scenario_id":"good-b","instrument":"EURUSD","timeframe":"H1","direction":"BULLISH","scenario_type":"BREAKOUT","trigger":{"level":1.1},"invalidation":{"level":1.0}},
    ]
    result=detect_duplicates(rows)
    assert result["eligible_count"]==2
    assert result["excluded_count"]==1
    assert result["duplicate_count"]==1
    assert result["excluded"][0]["reason"]=="NON_CANONICAL_FINGERPRINT_INPUT"
    assert result["execution_authorized"] is False


def test_duplicate_detector_does_not_crash_on_malformed_scenario_id_with_nan():
    result=detect_duplicates([{"scenario_id":float("nan"),"trigger":{"x":float("nan")}}])
    assert result["excluded_count"]==1
    assert result["excluded"][0]["scenario_id"] is None
    assert result["report_hash"]
