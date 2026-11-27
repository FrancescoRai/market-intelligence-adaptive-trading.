from market_intelligence.decision_cross_timeframe_consistency import compare_timeframe_biases
def test_mixed_biases():
 r=compare_timeframe_biases({"H1":"BULLISH","H4":"BEARISH"})
 assert r["state"]=="MIXED" and r["conflict_ratio"]==0.5
