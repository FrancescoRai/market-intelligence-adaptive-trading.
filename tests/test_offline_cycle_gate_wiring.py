"""Integration contract tests for offline cycle gate wiring."""
from market_intelligence.offline_intelligence_cycle import evaluate_offline_cycle_gates


def fixture():
    as_of="2026-11-27T12:00:00+00:00"
    tfs={}
    inventory={}
    quality={}
    for tf,ts in (("M15","2026-11-27T11:45:00+00:00"),("H1","2026-11-27T11:00:00+00:00"),("H4","2026-11-27T08:00:00+00:00"),("D1","2026-11-27T00:00:00+00:00")):
        inventory[tf]={"last":ts,"row_count":100}
        quality[tf]={"accepted":True,"errors":[]}
        tfs[tf]={"visible_feature_rows":100}
    context={"instrument":"XAUUSD","source":"LOCAL_PARQUET","quality":quality,"timeframes":tfs}
    review={"parquet_inventory":inventory}
    scenarios={"candidate_count":1,"candidates":[{"scenario_id":"s1"}]}
    lineage={"valid":True,"manifest_hash_valid":True,"files_valid":True}
    return context,review,scenarios,lineage,as_of


def test_gate_wiring_passes_data_checks_but_blocks_without_risk():
    context,review,scenarios,lineage,as_of=fixture()
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["freshness"]["passed"] is True
    assert result["source_quality_passed"] is True
    assert result["scenario_candidates_passed"] is True
    assert result["lineage_integrity_passed"] is True
    assert result["risk_assessment"]["status"]=="NOT_ASSESSED"
    assert "RISK_NOT_ASSESSED" in result["blockers"]
    assert result["status"]=="BLOCKED"
    assert result["execution_authorized"] is False


def test_gate_wiring_blocks_stale_data_and_invalid_lineage():
    context,review,scenarios,lineage,as_of=fixture()
    review["parquet_inventory"]["M15"]["last"]="2026-11-27T09:00:00+00:00"
    lineage["files_valid"]=False
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["freshness"]["passed"] is False
    assert result["lineage_integrity_passed"] is False
    assert "DATA_FRESHNESS_BLOCKED" in result["blockers"]
    assert "LINEAGE_INTEGRITY_BLOCKED" in result["blockers"]


def test_gate_wiring_blocks_quality_and_missing_scenarios():
    context,review,scenarios,lineage,as_of=fixture()
    context["quality"]["M15"]["accepted"]=False
    scenarios["candidate_count"]=0
    scenarios["candidates"]=[]
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["source_quality_passed"] is False
    assert result["scenario_candidates_passed"] is False
    assert "DATA_QUALITY_BLOCKED" in result["blockers"]
    assert "SCENARIO_CANDIDATES_UNAVAILABLE" in result["blockers"]



def test_gate_wiring_requires_all_four_timeframes():
    context,review,scenarios,lineage,as_of=fixture()
    review["parquet_inventory"].pop("D1")
    context["quality"].pop("D1")
    context["timeframes"].pop("D1")
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["freshness"]["passed"] is False
    assert "REQUIRED_TIMEFRAME_MISSING" in result["blockers"]


def test_gate_wiring_handles_malformed_scenario_payload_fail_closed():
    context,review,scenarios,lineage,as_of=fixture()
    scenarios=None
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["scenario_candidates_passed"] is False
    assert "SCENARIO_CANDIDATES_UNAVAILABLE" in result["blockers"]



def test_gate_wiring_blocks_quality_when_coverage_missing():
    context,review,scenarios,lineage,as_of=fixture()
    context["timeframes"]["H4"]["visible_feature_rows"]=0
    result=evaluate_offline_cycle_gates(context=context,review=review,scenarios=scenarios,lineage_checks=lineage,as_of=as_of)
    assert result["source_quality_passed"] is False
    assert "DATA_QUALITY_BLOCKED" in result["blockers"]
