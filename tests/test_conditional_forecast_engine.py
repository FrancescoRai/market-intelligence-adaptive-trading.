from market_intelligence.conditional_forecast_engine import build_conditional_forecasts


def sample():
    return {"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD",
        "as_of":"2026-11-27T12:00:00+00:00","timeframes":{"H1":{"features":[{
        "time":"2026-11-27T11:00:00+00:00","available_at":"2026-11-27T12:00:00+00:00",
        "close":1.10,"atr_14":0.001,"regime":"TREND"}]}}}


def test_forecast_envelopes_are_deterministic_and_fail_closed():
    r=build_conditional_forecasts(sample())
    assert r["forecast_count"]==4
    assert r["execution_authorized"] is False
    first=r["forecasts"][0]
    assert first["conditional_range"]["lower"] < first["reference_price"] < first["conditional_range"]["upper"]
    assert first["probability"] is None
    assert first["calibration_status"]=="NOT_CALIBRATED"


def test_future_rows_not_used():
    d=sample()
    d["timeframes"]["H1"]["features"][0]["available_at"]="2026-11-27T13:00:00+00:00"
    r=build_conditional_forecasts(d,as_of="2026-11-27T12:00:00+00:00")
    assert r["forecast_count"]==0
