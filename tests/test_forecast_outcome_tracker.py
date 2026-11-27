from market_intelligence.forecast_outcome_tracker import evaluate_forecast_outcomes

def test_not_mature_and_evaluated():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"3_BARS","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":0.9,"upper":1.1}}],"forecast_bundle_hash":"abc"}
 bars={"H1":[{"time":"2025-01-01T01:00:00Z","high":1.02,"low":.99,"close":1.01},{"time":"2025-01-01T02:00:00Z","high":1.03,"low":.98,"close":1.02}]}
 a=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T02:00:00Z")
 assert a["not_mature"]==1
 bars["H1"].append({"time":"2025-01-01T03:00:00Z","high":1.04,"low":.97,"close":1.03})
 b=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T03:00:00Z")
 assert b["evaluated"]==1 and b["results"][0]["endpoint_inside_forecast_range"]
