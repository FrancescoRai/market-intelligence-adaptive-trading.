from market_intelligence.forecast_feedback_diagnostics import build_forecast_feedback_diagnostics

def test_feedback_diagnostics_flag_low_sample_and_unresolved(monkeypatch):
    import market_intelligence.forecast_feedback_diagnostics as module
    review={"overall":{"records":2,"condition_met":1,"condition_not_met":1,"unclassified":0,"condition_met_rate":0.5,"rate_denominator":2},
      "groups":[],"outcome_record_count":2,"unique_forecasts_with_outcomes":1,"forecast_count_without_outcome":3,
      "report_hash":"hash","unresolved_forecasts":[{}, {}, {}]}
    monkeypatch.setattr(module,"review_persisted_forecast_outcomes",lambda **kwargs:review)
    report=build_forecast_feedback_diagnostics(symbol="XAUUSD",min_records=10)
    codes={x["code"] for x in report["alerts"]}
    assert "LOW_CLASSIFIED_SAMPLE" in codes
    assert "FORECASTS_WITHOUT_PERSISTED_OUTCOME" in codes
    assert "MULTIPLE_OUTCOMES_PER_FORECAST" in codes
    assert report["live_trading_enabled"] is False

def test_feedback_diagnostics_reject_invalid_minimum():
    import pytest
    with pytest.raises(ValueError):
        build_forecast_feedback_diagnostics(min_records=0)
