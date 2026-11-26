from market_intelligence.risk_review_envelope_contract import validate_risk_review_envelope

def test_valid_review_envelope_structure():
    envelope={"classification":"BLOCKED","execution_authorized":False,"risk_review_summary":{"classification":"BLOCKED","execution_authorized":False,"component_statuses":{"sizing":"BLOCKED","portfolio_exposure":"BLOCKED","circuit_breaker":"OPEN","risk_reference_store":"NOT_CONFIGURED"}}}
    r=validate_risk_review_envelope(envelope)
    assert r["status"]=="VALID_REVIEW_ENVELOPE"
    assert r["execution_authorized"] is False

def test_envelope_rejects_execution_authorization():
    envelope={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":True,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":True,"component_statuses":{"sizing":"SIZED_CANDIDATE","portfolio_exposure":"PASS_FOR_RISK_REVIEW","circuit_breaker":"CLOSED","risk_reference_store":"NOT_CONFIGURED"}}}
    r=validate_risk_review_envelope(envelope)
    assert r["status"]=="BLOCKED"
    assert "RISK_ENVELOPE_EXECUTION_FLAG_INVALID" in r["reason_codes"]

def test_envelope_missing_required_component_blocks():
    envelope={"classification":"BLOCKED","execution_authorized":False,"risk_review_summary":{"classification":"BLOCKED","execution_authorized":False,"component_statuses":{"sizing":"BLOCKED"}}}
    r=validate_risk_review_envelope(envelope)
    assert r["status"]=="BLOCKED"
