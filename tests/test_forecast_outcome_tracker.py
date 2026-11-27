from market_intelligence.forecast_outcome_tracker import evaluate_forecast_outcomes

def test_not_mature_and_evaluated():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"3_BARS","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":0.9,"upper":1.1}}],"forecast_bundle_hash":"abc"}
 bars={"H1":[{"time":"2025-01-01T01:00:00Z","high":1.02,"low":.99,"close":1.01},{"time":"2025-01-01T02:00:00Z","high":1.03,"low":.98,"close":1.02}]}
 a=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T02:00:00Z")
 assert a["not_mature"]==1
 bars["H1"].append({"time":"2025-01-01T03:00:00Z","high":1.04,"low":.97,"close":1.03})
 b=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T03:00:00Z")
 assert b["evaluated"]==1 and b["results"][0]["endpoint_inside_forecast_range"]

def test_duplicate_future_timestamps_not_double_counted():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"3_BARS","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}
 bar={"time":"2025-01-01T01:00:00Z","high":1.02,"low":.99,"close":1.01}
 out=evaluate_forecast_outcomes(f,bars_by_timeframe={"H1":[bar,bar]},as_of="2025-01-01T02:00:00Z")
 assert out["not_mature"]==1

def test_invalid_ohlc_rejected():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"1_BAR","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}
 bars={"H1":[{"time":"2025-01-01T01:00:00Z","high":.98,"low":.99,"close":1.01}]}
 out=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T01:00:00Z")
 assert out["results"][0]["status"]=="INVALID_FUTURE_BAR_OR_FORECAST_DATA"


def test_forecast_reference_after_cutoff_is_rejected():
 f={"forecasts":[{"forecast_id":"future","instrument":"EURUSD","timeframe":"H1","horizon":"1_BAR","reference_bar_time":"2025-01-01T02:00:00Z","issued_at":"2025-01-01T02:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}
 out=evaluate_forecast_outcomes(f,bars_by_timeframe={"H1":[]},as_of="2025-01-01T01:00:00Z")
 assert out["results"][0]["status"]=="INVALID_FORECAST_TIMING"


def test_in_progress_future_bar_not_counted_until_bar_close():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"1_BAR","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}
 bars={"H1":[{"time":"2025-01-01T01:30:00Z","high":1.02,"low":.99,"close":1.01}]}
 out=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T02:00:00Z")
 assert out["not_mature"]==1


def test_unsupported_timeframe_returns_explicit_status_without_crash():
    bundle={"forecasts":[{"forecast_id":"F1","timeframe":"Q1","reference_bar_time":"2026-11-27T10:00:00Z","horizon":"1_BAR","reference_price":1.0,"conditional_range":{"lower":0.9,"upper":1.1}}]}
    result=evaluate_forecast_outcomes(bundle,bars_by_timeframe={"Q1":[{"time":"2026-11-27T10:01:00Z","high":1.1,"low":0.9,"close":1.0}]},as_of="2026-11-27T12:00:00Z")
    assert result["results"][0]["status"]=="UNSUPPORTED_TIMEFRAME"

def test_invalid_future_timestamps_are_isolated():
 f={"forecasts":[{"forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":"1_BAR","reference_bar_time":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}
 bars={"H1":[{"time":"broken","high":1.1,"low":.9,"close":1.0},{"time":"2025-01-01T01:00:00Z","high":1.02,"low":.99,"close":1.01}]}
 out=evaluate_forecast_outcomes(f,bars_by_timeframe=bars,as_of="2025-01-01T02:00:00Z")
 assert out["evaluated"]==1
 assert out["results"][0]["endpoint_close"]==1.01\n assert out["results"][0]["invalid_timestamp_bars_skipped"]==1
