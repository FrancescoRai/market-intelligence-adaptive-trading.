import pytest
from market_intelligence.decision_review import build_decision_review


def snapshot():
 return {"instrument":"XAUUSD","as_of":"2026-11-24T10:00:00Z","evidence_graph":{"instrument":"XAUUSD","timeframe":"M15","as_of":"2026-11-24T10:00:00Z","source_coverage":{"structure_events":{"eligible_rows":1}},"nodes":[{"node_id":"b","instrument":"XAUUSD","timeframe":"M15","source_collection":"structure_events","available_at":"2026-11-24T09:45:00Z","payload":{"event_class":"BULLISH_BREAK"}}]}}

def definition():
 return {"scenario_id":"s","hypothesis":"BULLISH","timeframe":"M15","required_sources":["structure_events"],"triggers":[{"source_collection":"structure_events","field":"payload.event_class","operator":"eq","value":"BULLISH_BREAK"}],"invalidations":[]}

def base():
 return dict(snapshot=snapshot(),scenario_definitions=[definition()],quality_accepted=True,spread_within_limit=True,market_data_fresh=True,evidence_consistent=True)

def test_decision_review_eligible_for_review_is_not_execution_authorization():
 result=build_decision_review(**base(),risk_inputs=dict(equity=10000,risk_fraction=.01,entry_price=2000,stop_price=1990,point_value=1,lot_step=1))
 assert result["active_scenario_ids"]==["s"]
 assert result["review_status"]=="ELIGIBLE_FOR_REVIEW"
 assert result["execution_authorized"] is False

def test_decision_review_fails_closed_on_unknown_quality_and_risk():
 args=base();args["quality_accepted"]=None
 result=build_decision_review(**args,risk_approved=None)
 assert result["review_status"]=="NO_TRADE"
 assert result["gate"]["execution_authorized"] is False

def test_decision_review_blocks_when_no_scenario_active():
 args=base();args["scenario_definitions"][0]["triggers"][0]["value"]="OTHER"
 result=build_decision_review(**args,risk_approved=True)
 assert result["review_status"]=="NO_TRADE"
 assert "additional: no ACTIVE scenario in evaluated set" in result["gate"]["blockers"]

def test_decision_review_rejects_conflicting_risk_inputs():
    with pytest.raises(ValueError,match="not both"):
        build_decision_review(**base(),risk_inputs=dict(equity=10000,risk_fraction=.01,entry_price=2000,stop_price=1990),risk_approved=True)


def test_decision_review_rejects_nonboolean_gate_inputs():
    args=base()
    args["spread_within_limit"]=1
    with pytest.raises(ValueError,match="must be bool or None"):
        build_decision_review(**args,risk_approved=True)


def test_decision_review_rejects_invalid_additional_blocker_payload():
    with pytest.raises(ValueError,match="additional_blockers"):
        build_decision_review(**base(),risk_approved=True,additional_blockers="blocker")

def test_decision_review_blocks_invalid_snapshot_integrity():
    args=base()
    args["snapshot"]["evidence_graph"]["nodes"][0]["available_at"]="2026-11-24T10:05:00Z"
    result=build_decision_review(**args,risk_approved=True)
    assert result["snapshot_integrity"]["valid"] is False
    assert result["review_status"]=="NO_TRADE"
    assert any("snapshot integrity" in b for b in result["gate"]["blockers"])

def test_decision_review_invalid_snapshot_skips_scenario_engine():
    args=base()
    args["snapshot"]["evidence_graph"]["nodes"][0]["available_at"]="2026-11-24T10:05:00Z"
    result=build_decision_review(**args,risk_approved=True)
    assert result["snapshot_integrity"]["valid"] is False
    assert result["scenario_evaluation"]["scenario_count"]==0
    assert result["review_status"]=="NO_TRADE"
    assert any("snapshot integrity" in b for b in result["gate"]["blockers"])


def test_decision_review_rejects_missing_cutoff_timestamp():
    args=base()
    args["snapshot"]["as_of"]="invalid"
    with pytest.raises(ValueError,match="snapshot as_of"):
        build_decision_review(**args,risk_approved=True)


def test_decision_review_blocks_multiple_active_without_selection():
    args=base()
    second=definition(); second["scenario_id"]="s2"
    args["scenario_definitions"].append(second)
    result=build_decision_review(**args,risk_approved=True)
    assert result["review_status"]=="NO_TRADE"
    assert "additional: multiple ACTIVE scenarios require explicit selection" in result["gate"]["blockers"]
    assert result["selected_scenario"] is None


def test_decision_review_allows_explicit_selection_between_active_scenarios():
    args=base()
    second=definition(); second["scenario_id"]="s2"
    args["scenario_definitions"].append(second)
    result=build_decision_review(**args,risk_approved=True,selected_scenario_id="s2")
    assert result["review_status"]=="ELIGIBLE_FOR_REVIEW"
    assert result["selected_scenario"]["scenario_id"]=="s2"


def test_decision_review_rejects_selection_not_active():
    result=build_decision_review(**base(),risk_approved=True,selected_scenario_id="missing")
    assert result["review_status"]=="NO_TRADE"
    assert "additional: selected scenario is not ACTIVE in evaluated set" in result["gate"]["blockers"]


def test_decision_review_blocks_opposing_active_directional_scenarios():
    args=base()
    second=definition(); second["scenario_id"]="bear"; second["hypothesis"]="BEARISH"
    args["scenario_definitions"].append(second)
    result=build_decision_review(**args,risk_approved=True,selected_scenario_id="s")
    assert result["directional_conflict"] is True
    assert result["review_status"]=="NO_TRADE"
    assert "additional: opposing BULLISH and BEARISH scenarios are simultaneously ACTIVE" in result["gate"]["blockers"]
