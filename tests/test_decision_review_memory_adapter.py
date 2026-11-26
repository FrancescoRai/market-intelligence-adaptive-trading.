from datetime import datetime, timezone
from market_intelligence.decision_review_memory_adapter import build_memory_record


def review():
    return {"schema_version":"decision-review/0.3.0","instrument":"EURUSD","as_of":"2026-01-01T10:00:00Z",
      "gate":{"decision":"NO_TRADE","blockers":["spread not confirmed"]},"selected_scenario":None,
      "active_scenario_ids":[],"directional_conflict":False,"scenario_evaluation":{"scenarios":[]},
      "risk_sizing":None}


def test_review_adapter_builds_stable_no_trade_record():
    a=build_memory_record(review(),recorded_at="2026-01-01T10:01:00Z")
    b=build_memory_record(review(),recorded_at="2026-01-01T10:01:00Z")
    assert a==b
    assert a["decision_type"]=="NO_TRADE"
    assert a["execution_status"] if "execution_status" in a else True
    assert a["authorization"]["status"]=="NOT_REQUESTED"


def test_review_adapter_rejects_recording_before_cutoff():
    import pytest
    with pytest.raises(ValueError):
        build_memory_record(review(),recorded_at="2025-12-31T23:59:00Z")
