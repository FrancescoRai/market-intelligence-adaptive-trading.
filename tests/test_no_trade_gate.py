from market_intelligence.no_trade_gate import evaluate_no_trade_gate

def all_pass(**overrides):
    inputs=dict(data_quality_accepted=True,risk_approved=True,scenario_valid=True,spread_within_limit=True,market_data_fresh=True,evidence_consistent=True)
    inputs.update(overrides); return inputs

def test_clear_gate_only_eligible_for_review_not_execution():
    result=evaluate_no_trade_gate(**all_pass())
    assert result["decision"]=="ELIGIBLE_FOR_REVIEW"
    assert result["execution_authorized"] is False

def test_failed_gate_blocks_and_identifies_each_reason():
    result=evaluate_no_trade_gate(**all_pass(data_quality_accepted=False,risk_approved=False))
    assert result["decision"]=="NO_TRADE"
    assert len(result["blockers"])==2

def test_unknown_gate_input_fails_closed():
    result=evaluate_no_trade_gate(**all_pass(market_data_fresh=None))
    assert result["decision"]=="NO_TRADE"
    assert any("not confirmed" in item for item in result["blockers"])

def test_additional_blockers_and_validation():
    result=evaluate_no_trade_gate(**all_pass(),additional_blockers=["macro event risk"])
    assert result["decision"]=="NO_TRADE"
    assert result["blockers"][-1]=="additional: macro event risk"
