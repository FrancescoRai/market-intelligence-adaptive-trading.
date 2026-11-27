from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
def test_candidate_risk_review_rejects_scalar_bundle_values():
 decision={"classification":"TRADE_CANDIDATE","decision_id":"boundary"}
 inputs={k:{} for k in ("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")}
 inputs["proposal"]="bad"
 r=run_candidate_risk_review(decision=decision,inputs=inputs)
 assert r["status"]=="BLOCKED"
 assert "INPUT_NOT_MAPPING_OR_DATACLASS:proposal" in r["reason_codes"]
 assert r["execution_authorized"] is False
