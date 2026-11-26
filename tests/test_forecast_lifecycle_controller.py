from market_intelligence.forecast_lifecycle_controller import _dt


def test_controller_timestamp_requires_timezone():
    import pytest
    with pytest.raises(ValueError):
        _dt("2026-01-01T10:00:00")
    assert _dt("2026-01-01T10:00:00Z").tzinfo is not None
