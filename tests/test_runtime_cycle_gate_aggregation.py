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
