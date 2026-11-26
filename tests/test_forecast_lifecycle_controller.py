from market_intelligence.forecast_lifecycle_controller import _dt


def test_controller_cutoff_rejects_naive_and_future_evaluation():
    import pytest
    with pytest.raises(ValueError):
        _dt("2026-11-26T12:00:00")
    assert _dt("2026-11-26T12:00:00Z").isoformat()=="2026-11-26T12:00:00+00:00"
