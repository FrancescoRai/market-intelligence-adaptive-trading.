from market_intelligence.market_vision_engine import build_market_vision

def test_market_vision_summarizes_regime_and_conflict():
 c={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","status":"AVAILABLE","timeframes":{"H1":{"latest_regime":"TREND","features":[{"close":1}],"confirmed_swings":[]},"H4":{"latest_regime":"RANGE","features":[{"close":2}],"confirmed_swings":[{}]}}}
 r=build_market_vision(c);assert r["multi_timeframe_regime_conflict"] and r["dominant_regime_label"] in ("TREND","RANGE") and r["execution_authorized"] is False
