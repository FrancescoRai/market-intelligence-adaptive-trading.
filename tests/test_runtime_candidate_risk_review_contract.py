from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
def test_candidate_risk_review_fail_closed_when_inputs_absent():
 d={"classification":"TRADE_CANDIDATE","decision_id":"test"}
 r=run_candidate_risk_review(decision=d,inputs=None)
 assert r["status"]=="BLOCKED"
 assert "RISK_INPUTS_NOT_SUPPLIED" in r["reason_codes"]
 assert r["execution_authorized"] is False
def test_risk_review_not_applicable_for_non_candidate():
 r=run_candidate_risk_review(decision={"classification":"NO_TRADE"},inputs=None)
 assert r["status"]=="NOT_APPLICABLE"
