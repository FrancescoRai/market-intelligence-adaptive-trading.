from market_intelligence.local_agent_output_contract import validate_local_agent_analysis

def test_accepts_review_schema_and_rejects_execution_fields():
 p={"observed_facts":[],"source_evidence":[],"primary_hypothesis":"","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":[],"no_trade_conditions":[],"what_would_change_view":[]}
 assert validate_local_agent_analysis(p)["status"]=="VALIDATED_REVIEW_ONLY"
 p["order_request"]={};assert "FORBIDDEN_FIELD:order_request" in validate_local_agent_analysis(p)["errors"]

def test_detects_unknown_evidence_ref():
 p={"observed_facts":[],"source_evidence":["bad"],"primary_hypothesis":"","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":[],"no_trade_conditions":[],"what_would_change_view":[]}
 assert "UNKNOWN_EVIDENCE_REF:bad" in validate_local_agent_analysis(p,evidence_ids=["good"])["errors"]
