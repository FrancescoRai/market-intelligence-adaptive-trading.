from market_intelligence.local_agent_output_contract import validate_local_agent_analysis

def test_accepts_review_schema_and_rejects_execution_fields():
 p={"observed_facts":[],"source_evidence":[],"primary_hypothesis":"INSUFFICIENT_DATA","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[]}
 assert validate_local_agent_analysis(p)["status"]=="VALIDATED_REVIEW_ONLY"
 p["order_request"]={};assert "FORBIDDEN_FIELD:order_request" in validate_local_agent_analysis(p)["errors"]

def test_detects_unknown_evidence_ref():
 p={"observed_facts":[],"source_evidence":["bad"],"primary_hypothesis":"INSUFFICIENT_DATA","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[]}
 assert "SOURCE_EVIDENCE_ITEM_NOT_OBJECT" in validate_local_agent_analysis(p,evidence_ids=["good"])["errors"]
 p["source_evidence"]=[{"evidence_id":"bad","claim":"claim"}]
 assert "UNKNOWN_EVIDENCE_REF:bad" in validate_local_agent_analysis(p,evidence_ids=["good"])["errors"]

def test_rejects_unexpected_fields_and_citations_without_registry():
 p={"observed_facts":[],"source_evidence":["unregistered"],"primary_hypothesis":"INSUFFICIENT_DATA",
    "alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],
    "missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[],"extra":1}
 errors=validate_local_agent_analysis(p,evidence_ids=[])["errors"]
 assert "UNEXPECTED_FIELD:extra" in errors
 assert "SOURCE_EVIDENCE_ITEM_NOT_OBJECT" in errors

def test_requires_a_valid_news_citation_when_cutoff_visible_news_exists():
 p={"observed_facts":[],"source_evidence":[],"primary_hypothesis":"INSUFFICIENT_DATA",
    "alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],
    "missing_data":["closed OHLC"],"no_trade_conditions":["no price-backed review"],"what_would_change_view":[]}
 result=validate_local_agent_analysis(p,evidence_ids=["NEWS-a","market-b"],required_news_evidence_ids=["NEWS-a"])
 assert "REQUIRED_NEWS_EVIDENCE_NOT_CITED" in result["errors"]
 p["source_evidence"]=[{"evidence_id":"market-b"}]
 assert "REQUIRED_NEWS_EVIDENCE_NOT_CITED" in validate_local_agent_analysis(
     p,evidence_ids=["NEWS-a","market-b"],required_news_evidence_ids=["NEWS-a"]
 )["errors"]
 p["source_evidence"]=[{"evidence_id":"NEWS-a","claim":"unverified official publisher claim"}]
 assert validate_local_agent_analysis(
     p,evidence_ids=["NEWS-a","market-b"],required_news_evidence_ids=["NEWS-a"]
 )["status"]=="VALIDATED_REVIEW_ONLY"

def test_rejects_malformed_list_items_and_requires_report_of_available_market_observations():
 p={"observed_facts":[],"source_evidence":[],"primary_hypothesis":"INSUFFICIENT_DATA",
    "alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],
    "missing_data":[{"evidence_id":"scenario-id"}],"no_trade_conditions":[{"condition":"INSUFFICIENT_DATA"}],
    "what_would_change_view":[{"condition":"new evidence"}]}
 result=validate_local_agent_analysis(p,observations_available=True)
 assert "AVAILABLE_MARKET_OBSERVATIONS_NOT_REPORTED" in result["errors"]
 assert "FIELD_ITEMS_NOT_NONEMPTY_STRINGS:missing_data" in result["errors"]
 assert "FIELD_ITEMS_NOT_NONEMPTY_STRINGS:no_trade_conditions" in result["errors"]
 assert "FIELD_ITEMS_NOT_NONEMPTY_STRINGS:what_would_change_view" in result["errors"]

def test_scenario_requires_complete_review_fields_and_registered_evidence():
 p={"observed_facts":["One observed close"],"source_evidence":[],"primary_hypothesis":"Range remains unconfirmed",
    "alternative_hypotheses":[],"scenarios":[{"label":"breakout","direction":"BULLISH","trigger":"close above range"}],
    "invalidation_conditions":[],"uncertainties":[],"missing_data":[],"no_trade_conditions":[],"what_would_change_view":[]}
 errors=validate_local_agent_analysis(p,evidence_ids=[])["errors"]
 assert "SCENARIO_FIELD_REQUIRED:time_horizon" in errors
 assert "SCENARIO_FIELD_REQUIRED:invalidation" in errors
 assert "SCENARIO_EVIDENCE_IDS_NOT_LIST" in errors
 assert "SCENARIO_CAVEATS_INVALID" in errors
