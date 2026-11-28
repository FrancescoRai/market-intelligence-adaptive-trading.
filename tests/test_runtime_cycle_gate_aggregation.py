from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates


def _base():
    return dict(veto={"status":"PASS"},freshness={"status":"PASS"},event_risk={"status":"PASS"},
        decision={"classification":"NO_TRADE"},risk_review={"status":"NOT_APPLICABLE"},
        portfolio_guard={"status":"PASS"},portfolio_stress={"status":"PASS"},evidence_ledger={"status":"PASS"})


def test_aggregate_gate_ready_only_when_all_required_gates_pass():
    result=_aggregate_cycle_gates(**_base())
    assert result["status"]=="REVIEW_ONLY_READY"
    assert result["execution_authorized"] is False


def test_missing_portfolio_guard_is_incomplete_not_ready():
    data=_base(); data["portfolio_guard"]={"status":"NOT_RUN"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_INCOMPLETE"
    assert "PORTFOLIO_RISK" in result["incomplete"]


def test_blocked_freshness_blocks_cycle():
    data=_base(); data["freshness"]={"status":"BLOCKED","blockers":["STALE:H1"]}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="BLOCKED"
    assert "CONTEXT_FRESHNESS" in result["blockers"]


def test_trade_candidate_requires_independent_candidate_risk_pass():
    data=_base(); data["decision"]={"classification":"TRADE_CANDIDATE"}; data["risk_review"]={"status":"BLOCKED"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="BLOCKED"
    assert "CANDIDATE_RISK" in result["blockers"]


def test_missing_stress_review_prevents_ready():
    data=_base(); data["portfolio_stress"]={"status":"NOT_RUN"}
    assert _aggregate_cycle_gates(**data)["status"]=="REVIEW_ONLY_INCOMPLETE"


def test_unknown_decision_classification_blocks_fail_closed():
    data=_base(); data["decision"]={"classification":"SOME_UNKNOWN_VALUE"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="BLOCKED"
    assert "DECISION" in result["blockers"]


def test_methodology_catalog_gaps_are_advisory_but_conflict_blocks():
    data=_base()
    data["methodology_coverage"]={"summary":{"covered":1,"conflicted":0,"insufficient":11},"methodologies":[{} for _ in range(12)]}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_READY"
    data["methodology_coverage"]["summary"]["conflicted"]=1
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="BLOCKED"
    assert "METHODOLOGY_CONFLICTS" in result["blockers"]


def test_synthesized_ledger_status_passes_and_mixed_is_review_incomplete():
    data=_base(); data["evidence_ledger"]={"status":"SYNTHESIZED"}
    assert _aggregate_cycle_gates(**data)["status"]=="REVIEW_ONLY_READY"
    data["evidence_ledger"]={"status":"MIXED"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="BLOCKED"
    assert "EVIDENCE_LEDGER" in result["blockers"]


def test_pass_with_warnings_is_reviewable_not_incomplete():
    data=_base(); data["veto"]={"status":"PASS_WITH_WARNINGS"}; data["freshness"]={"status":"PASS_WITH_WARNINGS"}
    assert _aggregate_cycle_gates(**data)["status"]=="REVIEW_ONLY_READY"


def test_triggered_scenario_requires_lifecycle_evaluation():
    data=_base(); data["scenarios"]={"candidates":[{"scenario_id":"S1","trigger":{"price":1}}]}; data["scenario_lifecycle"]=[]
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_INCOMPLETE"
    assert "SCENARIO_LIFECYCLE" in result["incomplete"]


def test_scenario_lifecycle_gate_passes_when_triggered_candidates_evaluated():
    data=_base(); data["scenarios"]={"candidates":[{"scenario_id":"S1","trigger":{"price":1}}]}; data["scenario_lifecycle"]=[{"scenario_id":"S1","status":"EVALUATED"}]
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_READY"


def test_forecast_and_memory_gate_missing_outputs_are_incomplete():
    data=_base(); data["forecasts"]={}; data["decision_memory"]={"status":"NOT_RECORDED"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_INCOMPLETE"
    assert "FORECAST_OUTPUT" in result["incomplete"]
    assert "DECISION_MEMORY" in result["incomplete"]


def test_forecast_and_memory_gate_present_outputs_pass():
    data=_base(); data["forecasts"]={"items":[{"forecast_id":"F1"}]}; data["decision_memory"]={"status":"RECORDED_AND_READ_BACK"}
    result=_aggregate_cycle_gates(**data)
    assert result["status"]=="REVIEW_ONLY_READY"


def _candidate_gate_data():
 data=_base()
 data["decision"]={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"}
 data["risk_review"]={"status":"PASS_FOR_SHADOW_REVIEW"}
 data["scenarios"]={"candidates":[{"scenario_id":"S1","timeframe":"H1"}]}
 data["scenario_lifecycle"]=[{"scenario_id":"S1","status":"AWAITING_TRIGGER"}]
 data["forecasts"]={"forecast_count":1,"forecasts":[{"forecast_id":"F1"}]}
 data["scenario_forecast_linkage"]={"links":[{"scenario_id":"S1","association_count":1,"status":"LINKED"}]}
 data["forecast_ledger"]={"status":"PERSISTED_AND_READ_BACK","records":[{"forecast_id":"fc_S1","scenario_id":"S1","timeframe":"H1","record_type":"FORECAST"}]}
 return data


def test_candidate_admission_requires_selected_scenario_lifecycle_and_forecast_link():
 data=_candidate_gate_data()
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="REVIEW_ONLY_READY"
 assert result["candidate_admission"]=="REVIEW_ONLY"
 data["scenario_forecast_linkage"]={"links":[]}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "SCENARIO_FORECAST_LINKAGE" in result["blockers"]


def test_candidate_admission_blocks_abstention_even_when_raw_risk_passes():
 data=_candidate_gate_data()
 data["decision"]["abstention_guard"]={"abstained":True,"reason_codes":["SCENARIO_LIFECYCLE_MISSING"],"original_classification":"TRADE_CANDIDATE","original_selected_scenario_id":"S1"}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "SHADOW_ABSTENTION" in result["blockers"]


def test_candidate_admission_blocks_quality_or_freshness_warnings():
 data=_candidate_gate_data()
 data["veto"]={"status":"PASS_WITH_WARNINGS","warnings":["CONTINUITY_REQUIRES_REVIEW"]}
 assert "DATA_QUALITY" in _aggregate_cycle_gates(**data)["blockers"]
 data=_candidate_gate_data()
 data["freshness"]={"status":"PASS_WITH_WARNINGS","warnings":["AVAILABILITY_TIME_FALLBACK"]}
 assert "CONTEXT_FRESHNESS" in _aggregate_cycle_gates(**data)["blockers"]


def test_candidate_admission_blocks_incomplete_lifecycle_and_forecast_outputs():
 data=_candidate_gate_data()
 data["scenario_lifecycle"]=[]
 data["forecasts"]={"forecast_count":0,"forecasts":[]}
 data["scenario_forecast_linkage"]={"links":[]}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "SCENARIO_LIFECYCLE" in result["blockers"]
 assert "SCENARIO_FORECAST_LINKAGE" in result["blockers"]


def test_global_macro_and_cross_domain_context_are_visible_but_nonmandatory():
 data=_base()
 data["global_market_context"]={"status":"BLOCKED","coverage":{"available_domains":0,"issues":[{"error":"broken"}]}}
 data["cross_domain_context"]={"status":"BLOCKED","observations":[]}
 data["macro_context_status"]={"status":"BLOCKED","reason":"MACRO_CONTEXT_INVALID"}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]!="BLOCKED"
 assert result["candidate_admission"]=="NOT_APPLICABLE"
 assert any(g["gate"]=="GLOBAL_MARKET_CONTEXT" and g["required"] is False for g in result["gates"])
 assert any(g["gate"]=="MACRO_CONTEXT" and g["required"] is False for g in result["gates"])
 assert result["advisory_coverage"]["global_market_context"]["status"]=="BLOCKED"
 assert result["advisory_coverage"]["macro_context"]["status"]=="BLOCKED"


def test_configured_forecast_ledger_requires_successful_immutable_readback_for_candidate():
 data=_candidate_gate_data()
 data["forecast_ledger"]={"status":"INCOMPLETE","records":[],"rejected":[{"reason":"TEMPLATE_MISSING"}]}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "FORECAST_LEDGER_PERSISTENCE" in result["blockers"]
 data["forecast_ledger"]={"status":"PERSISTED_AND_READ_BACK","records":[{"forecast_id":"fc_1","scenario_id":"S1","timeframe":"H1","record_type":"FORECAST"}]}
 assert _aggregate_cycle_gates(**data)["status"]=="REVIEW_ONLY_READY"


def test_unconfigured_forecast_ledger_blocks_candidate_admission():
 data=_candidate_gate_data()
 data["forecast_ledger"]={"status":"NOT_CONFIGURED","records":[]}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "FORECAST_LEDGER_PERSISTENCE" in result["blockers"]
 gate=next(item for item in result["gates"] if item["gate"]=="FORECAST_LEDGER_PERSISTENCE")
 assert gate["required"] is True
 assert gate["status"]=="BLOCKED"


def test_candidate_forecast_ledger_record_must_match_selected_scenario_and_timeframe():
 data=_candidate_gate_data()
 data["forecast_ledger"]={"status":"PERSISTED_AND_READ_BACK","records":[{"forecast_id":"fc_other","scenario_id":"S2","timeframe":"H1","record_type":"FORECAST"}]}
 result=_aggregate_cycle_gates(**data)
 assert result["status"]=="BLOCKED"
 assert "FORECAST_LEDGER_PERSISTENCE" in result["blockers"]
 data["forecast_ledger"]["records"]=[{"forecast_id":"fc_wrong_tf","scenario_id":"S1","timeframe":"M15","record_type":"FORECAST"}]
 assert "FORECAST_LEDGER_PERSISTENCE" in _aggregate_cycle_gates(**data)["blockers"]
