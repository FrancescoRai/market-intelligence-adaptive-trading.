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
    assert "CONTEXT_FRESHNESS" in result["blockers"]]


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
