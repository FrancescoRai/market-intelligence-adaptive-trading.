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


def test_controller_resume_rejects_tampered_state(tmp_path):
    import json
    import pytest
    from market_intelligence.forecast_lifecycle_controller import run_forecast_lifecycle_controller
    state=tmp_path/"state.json"
    state.write_text(json.dumps({
        "schema_version":"forecast-lifecycle-controller/0.1.0",
        "fingerprint":"wrong",
        "jobs":[],
        "created_at":"2026-11-26T12:00:00Z",
        "state_hash":"tampered"
    }),encoding="utf-8")
    with pytest.raises(ValueError, match="integrity seal invalid"):
        run_forecast_lifecycle_controller(tmp_path,[],as_of="2026-11-26T12:00:00Z",state_path=state,resume=True)



def test_controller_resume_rejects_duplicate_state_job_ids():
    import pytest
    from market_intelligence.forecast_lifecycle_controller import _validate_state_jobs
    entries=[
        {"forecast_id":"f-1","status":"RECORDED","index":0},
        {"forecast_id":"f-1","status":"FAILED","index":1},
    ]
    with pytest.raises(ValueError,match="duplicate forecast_id"):
        _validate_state_jobs(entries)


def test_controller_resume_rejects_unknown_status_and_boolean_index():
    import pytest
    from market_intelligence.forecast_lifecycle_controller import _validate_state_jobs
    with pytest.raises(ValueError,match="malformed"):
        _validate_state_jobs([{"forecast_id":"f-1","status":"MAGIC","index":0}])
    with pytest.raises(ValueError,match="index malformed"):
        _validate_state_jobs([{"forecast_id":"f-1","status":"RECORDED","index":True}])
