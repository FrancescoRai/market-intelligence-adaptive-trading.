from market_intelligence.forecast_outcome_tracker import evaluate_forecast_outcomes


def _forecast(*,horizon="3_BARS",reference_bar_time="2025-01-01T00:00:00Z"):
    return {
        "forecast_id":"x","instrument":"EURUSD","timeframe":"H1","horizon":horizon,
        "reference_bar_time":reference_bar_time,
        "source_available_at":"2025-01-01T00:00:00Z",
        "issued_at":"2025-01-01T00:00:00Z",
        "available_at":"2025-01-01T00:00:00Z",
        "reference_price":1.0,
        "conditional_range":{"lower":0.9,"upper":1.1},
    }


def test_not_mature_then_evaluated_using_closed_bars():
    bundle={"forecasts":[_forecast()],"forecast_bundle_hash":"abc"}
    bars={"H1":[
        {"time":"2025-01-01T01:00:00Z","open":1.0,"high":1.02,"low":0.99,"close":1.01},
        {"time":"2025-01-01T02:00:00Z","open":1.01,"high":1.03,"low":0.98,"close":1.02},
    ]}
    immature=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-01T02:00:00Z")
    assert immature["not_mature"]==1
    bars["H1"].extend([
        {"time":"2025-01-01T03:00:00Z","open":1.02,"high":1.04,"low":0.97,"close":1.03},
        {"time":"2025-01-01T04:00:00Z","open":1.03,"high":1.05,"low":0.96,"close":1.04},
    ])
    mature=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-01T04:00:00Z")
    assert mature["evaluated"]==1
    assert mature["results"][0]["endpoint_inside_forecast_range"] is True
    assert mature["results"][0]["endpoint_time"]=="2025-01-01T04:00:00+00:00"


def test_duplicate_future_timestamps_are_excluded_not_double_counted():
    bundle={"forecasts":[_forecast(horizon="1_BAR")]}
    first={"time":"2025-01-01T01:00:00Z","open":1.0,"high":1.02,"low":0.99,"close":1.01}
    next_bar={"time":"2025-01-01T02:00:00Z","open":1.01,"high":1.03,"low":0.98,"close":1.02}
    result=evaluate_forecast_outcomes(bundle,{"H1":[first,dict(first),next_bar]},as_of="2025-01-01T02:00:00Z")
    assert result["not_mature"]==1
    assert result["results"][0]["duplicate_bar_timestamps_excluded"]==1


def test_invalid_closed_ohlc_is_rejected():
    bundle={"forecasts":[_forecast(horizon="1_BAR")]}
    bars={"H1":[
        {"time":"2025-01-01T01:00:00Z","open":1.0,"high":0.98,"low":0.99,"close":1.01},
        {"time":"2025-01-01T02:00:00Z","open":1.01,"high":1.02,"low":1.0,"close":1.01},
    ]}
    result=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-01T02:00:00Z")
    assert result["results"][0]["status"]=="INVALID_FUTURE_BAR_OR_FORECAST_DATA"


def test_future_forecast_reference_or_issuance_is_rejected():
    future=_forecast(horizon="1_BAR",reference_bar_time="2025-01-01T02:00:00Z")
    future["source_available_at"]="2025-01-01T02:00:00Z"
    future["issued_at"]="2025-01-01T02:00:00Z"
    future["available_at"]="2025-01-01T02:00:00Z"
    result=evaluate_forecast_outcomes({"forecasts":[future]},{"H1":[]},as_of="2025-01-01T01:00:00Z")
    assert result["results"][0]["status"]=="INVALID_FORECAST_TIMING"


def test_in_progress_future_bar_not_counted_until_next_open():
    bundle={"forecasts":[_forecast(horizon="1_BAR")]}
    bars={"H1":[
        {"time":"2025-01-01T01:30:00Z","open":1.0,"high":1.02,"low":0.99,"close":1.01},
        {"time":"2025-01-01T02:30:00Z","open":1.01,"high":1.03,"low":0.98,"close":1.02},
    ]}
    result=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-01T02:00:00Z")
    assert result["not_mature"]==1


def test_unsupported_timeframe_returns_explicit_status():
    forecast=_forecast(horizon="1_BAR")
    forecast["timeframe"]="Q1"
    result=evaluate_forecast_outcomes({"forecasts":[forecast]},{"Q1":[]},as_of="2025-01-01T02:00:00Z")
    assert result["results"][0]["status"]=="UNSUPPORTED_TIMEFRAME_OR_HORIZON"


def test_invalid_bar_timestamps_are_isolated():
    bundle={"forecasts":[_forecast(horizon="1_BAR")]}
    bars={"H1":[
        {"time":"broken","high":1.1,"low":0.9,"close":1.0},
        {"time":"2025-01-01T01:00:00Z","open":1.0,"high":1.02,"low":0.99,"close":1.01},
        {"time":"2025-01-01T02:00:00Z","open":1.01,"high":1.03,"low":0.98,"close":1.02},
    ]}
    result=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-01T02:00:00Z")
    assert result["evaluated"]==1
    assert result["results"][0]["endpoint_close"]==1.01
    assert result["results"][0]["invalid_timestamp_bars_skipped"]==1


def test_forecast_requires_source_available_and_issue_times():
    forecast=_forecast(horizon="1_BAR")
    forecast.pop("source_available_at")
    result=evaluate_forecast_outcomes({"forecasts":[forecast]},{"H1":[]},as_of="2025-01-01T02:00:00Z")
    assert result["results"][0]["status"]=="REFERENCE_OR_ISSUANCE_AVAILABILITY_UNVERIFIED"


def test_next_observed_bar_open_confirms_close_across_session_gap():
    bundle={"forecasts":[_forecast(horizon="1_BAR")]}
    bars={"H1":[
        {"time":"2025-01-02T15:00:00Z","open":1.0,"high":1.02,"low":0.99,"close":1.01},
        {"time":"2025-01-05T22:00:00Z","open":1.01,"high":1.03,"low":0.98,"close":1.02},
    ]}
    result=evaluate_forecast_outcomes(bundle,bars,as_of="2025-01-05T22:00:00Z")
    assert result["evaluated"]==1
    assert result["results"][0]["endpoint_time"]=="2025-01-05T22:00:00+00:00"


def test_forecast_reference_availability_order_must_precede_issue_and_publication():
 forecast=_forecast(horizon="1_BAR")
 forecast["source_available_at"]="2025-01-01T00:01:00Z"
 result=evaluate_forecast_outcomes({"forecasts":[forecast]},{"H1":[]},as_of="2025-01-01T02:00:00Z")
 assert result["results"][0]["status"]=="INVALID_FORECAST_TIMING"
 forecast=_forecast(horizon="1_BAR")
 forecast["available_at"]="2025-01-01T00:00:00Z"
 forecast["issued_at"]="2025-01-01T00:01:00Z"
 result=evaluate_forecast_outcomes({"forecasts":[forecast]},{"H1":[]},as_of="2025-01-01T02:00:00Z")
 assert result["results"][0]["status"]=="INVALID_FORECAST_TIMING"


def test_bars_before_forecast_publication_are_never_counted():
    forecast=_forecast(horizon="1_BAR")
    forecast["source_available_at"]="2025-01-01T00:00:00Z"
    forecast["issued_at"]="2025-01-01T02:00:00Z"
    forecast["available_at"]="2025-01-01T02:00:00Z"
    bars={"H1":[
        {"time":"2025-01-01T01:00:00Z","open":1.0,"high":1.5,"low":0.8,"close":1.4},
        {"time":"2025-01-01T02:00:00Z","open":1.4,"high":1.45,"low":1.35,"close":1.42},
        {"time":"2025-01-01T03:00:00Z","open":1.42,"high":1.46,"low":1.4,"close":1.43},
    ]}
    result=evaluate_forecast_outcomes({"forecasts":[forecast]},bars,as_of="2025-01-01T03:00:00Z")
    assert result["evaluated"]==1
    assert result["results"][0]["observed_low"]==1.35
    assert result["results"][0]["observed_high"]==1.45
