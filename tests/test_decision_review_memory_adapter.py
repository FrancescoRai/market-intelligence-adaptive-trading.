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


def test_evidence_attribution_is_scoped_to_selected_scenario():
    rv=review()
    rv["selected_scenario"]={"scenario_id":"chosen","hypothesis":"BULLISH"}
    rv["scenario_evaluation"]={"scenarios":[
      {"scenario_id":"chosen","status":"ACTIVE","trigger_evaluations":[{"matched_node_ids":["n1"]}],"invalidation_evaluations":[]},
      {"scenario_id":"other","status":"WATCH","trigger_evaluations":[{"matched_node_ids":["n2"]}],"invalidation_evaluations":[]}
    ],"evidence_graph":{"nodes":[
      {"node_id":"n1","available_at":"2026-01-01T09:00:00Z","source_collection":"price"},
      {"node_id":"n2","available_at":"2026-01-01T09:00:00Z","source_collection":"macro"}
    ]}}
    record=build_memory_record(rv,recorded_at="2026-01-01T10:01:00Z")
    assert [x["ref_id"] for x in record["evidence_refs"]]==["n1"]

def test_adapter_accepts_explicit_forecast_links():
    record=build_memory_record(review(),recorded_at="2026-01-01T10:01:00Z",
                              forecast_refs=[{"forecast_id":"forecast-1"}])
    assert record["forecast_refs"] == [{"forecast_id":"forecast-1"}]
