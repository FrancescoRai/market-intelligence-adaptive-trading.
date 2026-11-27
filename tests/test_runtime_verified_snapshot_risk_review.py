from market_intelligence.runtime_verified_snapshot_risk_review import review_verified_snapshot_package

def test_rejects_non_candidate_decision_before_loading_file():
 r=review_verified_snapshot_package(snapshot_path="nonexistent",decision={"classification":"NO_TRADE"},policy=None,proposal=None,exposure_policy=None)
 assert r["status"]=="BLOCKED"
 assert r["reason_codes"]==["DECISION_NOT_TRADE_CANDIDATE"]
 assert r["execution_authorized"] is False

def test_rejects_invalid_explicit_policy_types_before_loading_file():
 r=review_verified_snapshot_package(snapshot_path="nonexistent",decision={"classification":"TRADE_CANDIDATE"},policy={},proposal={},exposure_policy={})
 assert r["status"]=="BLOCKED"
 assert r["reason_codes"]==["EXPLICIT_POLICY_PROPOSAL_OR_EXPOSURE_POLICY_TYPE_INVALID"]

def test_rejects_malformed_options_with_invalid_core_types_fail_closed():
 r=review_verified_snapshot_package(snapshot_path="nonexistent",decision={"classification":"TRADE_CANDIDATE"},policy={},proposal={},exposure_policy={},pipeline_options=[])
 assert r["status"]=="BLOCKED"
 assert r["execution_authorized"] is False
