from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
def test_candidate_risk_review_rejects_wrong_typed_bundle():
 decision={"classification":"TRADE_CANDIDATE","decision_id":"boundary"}
 inputs={k:object() for k in ("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")}
 r=run_candidate_risk_review(decision=decision,inputs=inputs)
 assert r["status"]=="BLOCKED"
 assert "RISK_INPUT_TYPE_MISMATCH:proposal" in r["reason_codes"]
 assert r["execution_authorized"] is False
