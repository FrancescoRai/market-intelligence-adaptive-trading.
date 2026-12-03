from market_intelligence.local_agent_output_contract import validate_local_agent_analysis

def test_accepts_review_schema_and_rejects_execution_fields():
 p={"observed_facts":[],"source_evidence":[],"primary_hypothesis":"INSUFFICIENT_DATA","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[]}
 assert validate_local_agent_analysis(p)["status"]=="VALIDATED_REVIEW_ONLY"
 p["order_request"]={};assert "FORBIDDEN_FIELD:order_request" in validate_local_agent_analysis(p)["errors"]

def test_detects_unknown_evidence_ref():
 p={"observed_facts":[],"source_evidence":["bad"],"primary_hypothesis":"INSUFFICIENT_DATA","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[]}
 assert "UNKNOWN_EVIDENCE_REF:bad" in validate_local_agent_analysis(p,evidence_ids=["good"])["errors"]

def test_rejects_unexpected_fields_and_citations_without_registry():
 p={"observed_facts":[],"source_evidence":["unregistered"],"primary_hypothesis":"INSUFFICIENT_DATA",
    "alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],
    "missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[],"extra":1}
 errors=validate_local_agent_analysis(p,evidence_ids=[])["errors"]
 assert "UNEXPECTED_FIELD:extra" in errors
 assert "UNKNOWN_EVIDENCE_REF:unregistered" in errors
