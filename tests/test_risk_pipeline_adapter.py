from market_intelligence.risk_pipeline_adapter import adapt_risk_review
def test_risk_adapter_blocks_missing_or_inadequate_risk():
 p=adapt_risk_review(decision={"decision_id":"d","decision_type":"TRADE_CANDIDATE"},risk_review={},as_of="2026-01-01T00:00:00Z")
 assert p["status"]=="BLOCKED"
 assert p["execution_authorized"] is False


BASELINE_STATUS={
    "sizing":"SIZED_CANDIDATE",
    "portfolio_exposure":"PASS_FOR_RISK_REVIEW",
    "account_state":"PASS_ACCOUNT_STATE_REVIEW",
    "daily_loss":"PASS_DAILY_LOSS_REVIEW",
    "drawdown":"PASS_DRAWDOWN_REVIEW",
    "transaction_cost":"PASS_TRANSACTION_COST_REVIEW",
    "aggregate_stop_risk":"PASS_FOR_RISK_REVIEW",
    "projected_margin":"PASS_FOR_RISK_REVIEW",
    "risk_configuration_profile":"PASS_PROFILE_REVIEW",
    "circuit_breaker":"CLOSED",
    "risk_reference_store":"PASS_FOR_RISK_REVIEW",
}


def _review(component_statuses):
    return {
        "classification":"PASS_FOR_RISK_REVIEW",
        "as_of":"2026-01-01T11:00:00Z",
        "execution_authorized":False,
        "envelope_validation":{"status":"VALID_REVIEW_ENVELOPE"},
        "risk_review_summary":{
            "classification":"PASS_FOR_RISK_REVIEW",
            "component_statuses":component_statuses,
            "blocked_components":[],
            "execution_authorized":False,
            "reason_codes":[],
        },
    }


def test_adapter_blocks_pass_when_required_components_are_not_configured():
    partial={"sizing":"SIZED_CANDIDATE","portfolio_exposure":"PASS_FOR_RISK_REVIEW"}
    result=adapt_risk_review(
        decision={"decision_id":"d1","classification":"TRADE_CANDIDATE"},
        risk_review=_review(partial),
        as_of="2026-01-01T12:00:00Z",
    )
    assert result["status"]=="BLOCKED"
    assert result["risk_completeness_review"]["status"]=="BLOCKED"
    assert "RISK_REQUIRED_COMPONENT_NOT_CONFIGURED:daily_loss" in result["adapter_blockers"]
    assert result["execution_authorized"] is False
    assert result["order_submission_allowed"] is False


def test_adapter_pass_requires_full_baseline_and_valid_envelope():
    result=adapt_risk_review(
        decision={"decision_id":"d2","classification":"TRADE_CANDIDATE","instrument":"EURUSD"},
        risk_review=_review(BASELINE_STATUS),
        as_of="2026-01-01T12:00:00Z",
    )
    assert result["risk_completeness_review"]["status"]=="PASS"
    assert result["status"]=="PASS_FOR_SHADOW_REVIEW"
    assert result["execution_authorized"] is False
    assert result["order_submission_allowed"] is False


def test_adapter_blocks_missing_risk_review_envelope():
    review=_review(BASELINE_STATUS)
    review.pop("envelope_validation")
    result=adapt_risk_review(
        decision={"decision_id":"d3","classification":"TRADE_CANDIDATE"},
        risk_review=review,
        as_of="2026-01-01T12:00:00Z",
    )
    assert result["status"]=="BLOCKED"
    assert "RISK_REVIEW_ENVELOPE_NOT_VALID" in result["adapter_blockers"]
