"""Contract tests for persisted outcome review; intentionally not executed."""
from market_intelligence.forecast_outcome_review import _aggregate


def test_aggregate_classifies_threshold_results():
    records = [
        {"outcome": {"result": {"threshold_condition_met": True}}},
        {"outcome": {"result": {"threshold_condition_met": False}}},
        {"outcome": {"result": {}}},
    ]
    result = _aggregate(records)
    assert result["records"] == 3
    assert result["condition_met"] == 1
    assert result["condition_not_met"] == 1
    assert result["unclassified"] == 1
    assert result["condition_met_rate"] == 0.5


def test_aggregate_empty_rate_is_none():
    result = _aggregate([])
    assert result["records"] == 0
    assert result["condition_met_rate"] is None

def test_aggregate_reports_unique_forecasts_when_record_context_present():
    records=[
      {"forecast":{"forecast_id":"f1"},"outcome":{"result":{"threshold_condition_met":True}}},
      {"forecast":{"forecast_id":"f1"},"outcome":{"result":{"threshold_condition_met":False}}},
      {"forecast":{"forecast_id":"f2"},"outcome":{"result":{"threshold_condition_met":True}}},
    ]
    result=_aggregate(records)
    assert result["records"]==3
    assert result["unique_forecasts"]==2
    assert result["rate_denominator"]==3

def test_review_normalizes_missing_status_in_rollup(monkeypatch, tmp_path):
    from market_intelligence import forecast_outcome_review as module
    forecast={"record_type":"FORECAST","instrument":"XAUUSD","forecast_id":"f1",
      "timeframe":"H1","model_version":"m1","evaluation":{"timeframe":"H1"}}
    outcome={"result":{"threshold_condition_met":True}}
    monkeypatch.setattr(module,"list_forecasts",lambda root:[forecast])
    monkeypatch.setattr(module,"load_outcomes",lambda root,fid:[outcome])
    report=module.review_persisted_forecast_outcomes(ledger_root=tmp_path)
    assert report["outcome_status_counts"]=={"UNSPECIFIED":1}
    assert report["unique_forecasts_with_outcomes"]==1
