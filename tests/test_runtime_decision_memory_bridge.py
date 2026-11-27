from tempfile import TemporaryDirectory
from datetime import datetime,timezone
from market_intelligence.runtime_decision_memory_bridge import persist_shadow_assessment

def test_persists_review_only_assessment():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-test-123","instrument":"EURUSD","selected_scenario_id":"SC-test","rationale":"Evidence alignment","decision_hash":"abc"}
    scenario={"bundle_hash":"sb","candidates":[]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        assert result["status"]=="RECORDED_AND_READ_BACK"
        assert result["record"]["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"
        assert result["record"]["authorization"]["status"]=="NOT_REQUESTED"
