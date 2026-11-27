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


def test_unsorted_rows_select_latest_causal_feature():
    d=sample()
    older={"time":"2026-11-27T09:00:00+00:00","available_at":"2026-11-27T10:00:00+00:00","close":1.08,"atr_14":0.002,"regime":"OLD"}
    newer={"time":"2026-11-27T11:00:00+00:00","available_at":"2026-11-27T11:30:00+00:00","close":1.12,"atr_14":0.003,"regime":"NEW"}
    d["timeframes"]["H1"]["features"]=[newer,older]
    r=build_conditional_forecasts(d,as_of="2026-11-27T12:00:00+00:00")
    assert r["forecast_count"]==4
    assert all(x["reference_price"]==1.12 and x["regime"]=="NEW" for x in r["forecasts"])


def test_future_row_does_not_mask_latest_eligible_row():
    d=sample()
    eligible=d["timeframes"]["H1"]["features"][0]
    future={"time":"2026-11-27T12:30:00+00:00","available_at":"2026-11-27T13:00:00+00:00","close":1.15,"atr_14":0.004}
    d["timeframes"]["H1"]["features"]=[eligible,future]
    r=build_conditional_forecasts(d,as_of="2026-11-27T12:00:00+00:00")
    assert r["forecast_count"]==4
    assert all(x["reference_price"]==1.10 for x in r["forecasts"])


def test_forecast_output_availability_is_distinct_from_source_availability():
    r=build_conditional_forecasts(sample())
    forecast=r["forecasts"][0]
    assert forecast["issued_at"]==r["as_of"]
    assert forecast["available_at"]==forecast["issued_at"]
    assert forecast["source_available_at"]=="2026-11-27T12:00:00+00:00"


def test_missing_or_naive_source_availability_is_not_forecastable():
    d=sample()
    row=d["timeframes"]["H1"]["features"][0]
    row["available_at"]="2026-11-27T11:00:00"
    assert build_conditional_forecasts(d)["forecast_count"]==0
    row["available_at"]=None
    row.pop("feature_available_at",None)
    assert build_conditional_forecasts(d)["forecast_count"]==0


def test_future_evidence_cutoff_is_rejected():
    import pytest
    with pytest.raises(ValueError):
        build_conditional_forecasts(sample(),evidence={"schema_version":"market-evidence/0.1.0","as_of":"2026-11-27T13:00:00Z"},as_of="2026-11-27T12:00:00Z")
