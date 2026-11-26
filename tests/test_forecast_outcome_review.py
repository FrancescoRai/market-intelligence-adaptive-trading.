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
