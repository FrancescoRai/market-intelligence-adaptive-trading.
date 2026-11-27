from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
def test_missing_inputs_fail_closed():
 d={"classification":"TRADE_CANDIDATE","decision_id":"d","as_of":"2026-01-01T00:00:00Z"}
 r=run_candidate_risk_review(decision=d)
 assert r["status"]=="BLOCKED" and not r["execution_authorized"]
 assert "RISK_INPUTS_NOT_SUPPLIED" in r["reason_codes"]
def test_non_candidate_not_applicable():
 r=run_candidate_risk_review(decision={"classification":"NO_TRADE"})
 assert r["status"]=="NOT_APPLICABLE"
