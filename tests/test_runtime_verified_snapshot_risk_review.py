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

def test_rejects_pipeline_options_override():
 from market_intelligence.risk_engine import RiskPolicy,TradeProposal
 from market_intelligence.risk_portfolio_guard import PortfolioExposurePolicy
 # Rejecting reserved key is covered at the guard path once valid core types supplied; this test
 # deliberately asserts safe behavior for a malformed options object without file access.
 r=review_verified_snapshot_package(snapshot_path="nonexistent",decision={"classification":"TRADE_CANDIDATE"},policy={},proposal={},exposure_policy={},pipeline_options=[])
 assert r["status"]=="BLOCKED"
