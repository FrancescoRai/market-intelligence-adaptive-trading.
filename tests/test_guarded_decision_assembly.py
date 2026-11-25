from types import SimpleNamespace
from market_intelligence.guarded_decision_assembly import assemble_guarded_decision


def test_assembly_ready_requires_all_gates():
    r=assemble_guarded_decision(assessment={"classification":"ASSESSMENT_READY_FOR_RISK_REVIEW","assessment_id":"a"},
        sizing=SimpleNamespace(status="SIZED_CANDIDATE",proposal_id="p"),
        portfolio_risk=SimpleNamespace(status="WITHIN_LIMIT"),
        account_limits=SimpleNamespace(status="WITHIN_LIMIT"))
    assert r.status=="READY_FOR_OPERATOR_OR_PAPER_REVIEW"
    assert r.output=="NO_ORDER"


def test_any_gate_failure_blocks():
    r=assemble_guarded_decision(assessment={"classification":"NO_ACTION"},
        sizing=SimpleNamespace(status="REJECTED"),
        portfolio_risk=SimpleNamespace(status="BLOCKED"),
        account_limits=SimpleNamespace(status="BLOCKED"))
    assert r.status=="BLOCKED"
    assert len(r.reasons)==4
