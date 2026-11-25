from types import SimpleNamespace
from market_intelligence.risk_review_envelope import assemble_risk_review_envelope, risk_review_envelope_to_dict


def test_envelope_all_gates_pass():
    sizing=SimpleNamespace(status="SIZED_CANDIDATE",candidate_volume="0.2",estimated_loss_at_candidate="100")
    portfolio=SimpleNamespace(status="WITHIN_LIMIT",combined_stop_risk="300")
    daily=SimpleNamespace(status="WITHIN_LIMIT",loss_fraction="0.005")
    assessment={"classification":"ASSESSMENT_READY_FOR_RISK_REVIEW","assessment_id":"a1"}
    r=assemble_risk_review_envelope(assessment=assessment,sizing=sizing,portfolio=portfolio,daily_guard=daily)
    assert r.status=="RISK_REVIEW_READY"
    assert r.execution=="NOT_AUTHORIZED"
    assert risk_review_envelope_to_dict(r)["execution"]=="NOT_AUTHORIZED"


def test_envelope_vetoes_any_failed_guard():
    sizing=SimpleNamespace(status="SIZED_CANDIDATE",candidate_volume="0.2",estimated_loss_at_candidate="100")
    portfolio=SimpleNamespace(status="BLOCKED",combined_stop_risk="500")
    daily=SimpleNamespace(status="BREACHED",loss_fraction="0.04")
    assessment={"classification":"READY","assessment_id":"a2"}
    r=assemble_risk_review_envelope(assessment=assessment,sizing=sizing,portfolio=portfolio,daily_guard=daily)
    assert r.status=="BLOCKED"
    assert "PORTFOLIO_RISK_NOT_WITHIN_LIMIT" in r.reasons
    assert "DAILY_LOSS_GUARD_NOT_WITHIN_LIMIT" in r.reasons


def test_envelope_vetoes_unready_assessment_and_sizing():
    sizing=SimpleNamespace(status="REJECTED")
    portfolio=SimpleNamespace(status="WITHIN_LIMIT")
    daily=SimpleNamespace(status="WITHIN_LIMIT")
    r=assemble_risk_review_envelope(assessment={"classification":"NO_ACTION"},sizing=sizing,portfolio=portfolio,daily_guard=daily)
    assert r.status=="BLOCKED"
