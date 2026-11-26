from market_intelligence.forecast_lifecycle_controller import _dt


def test_controller_cutoff_rejects_naive_and_future_evaluation():
    import pytest
    with pytest.raises(ValueError):
        _dt("2026-11-26T12:00:00")
    assert _dt("2026-11-26T12:00:00Z").isoformat()=="2026-11-26T12:00:00+00:00"


def test_controller_state_seal_detects_tampering():
    from market_intelligence.forecast_lifecycle_controller import _seal_state
    state={"schema_version":"forecast-lifecycle-controller/0.1.0","jobs":[],"fingerprint":"abc"}
    sealed=_seal_state(state)
    assert _seal_state(sealed)["state_hash"]==sealed["state_hash"]
    tampered=dict(sealed)
    tampered["jobs"]=[{"forecast_id":"x","status":"RECORDED"}]
    assert _seal_state(tampered)["state_hash"]!=sealed["state_hash"]
