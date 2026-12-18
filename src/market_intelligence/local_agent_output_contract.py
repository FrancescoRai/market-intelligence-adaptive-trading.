"""Validation contract for local AI market-analysis outputs; no execution fields accepted."""
from __future__ import annotations
from typing import Any
REQUIRED=("observed_facts","source_evidence","primary_hypothesis","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view")
def validate_local_agent_analysis(payload:Any,*,evidence_ids=None,required_news_evidence_ids=None,observations_available=False):
 result={"schema_version":"local-agent-analysis-validation/0.3.0","status":"REJECTED","errors":[],"warnings":[],"execution_authorized":False,"order_submission_allowed":False}
 if not isinstance(payload,dict):result["errors"].append("OUTPUT_NOT_OBJECT");return result
 extra=sorted(set(payload)-set(REQUIRED))
 result["errors"].extend("UNEXPECTED_FIELD:"+str(key) for key in extra)
 missing=[k for k in REQUIRED if k not in payload];result["errors"].extend("MISSING_FIELD:"+k for k in missing)
 for key in ("observed_facts","source_evidence","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view"):
  if key in payload and not isinstance(payload[key],list):result["errors"].append("FIELD_NOT_LIST:"+key)
 text_fields=("observed_facts","alternative_hypotheses","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view")
 for key in text_fields:
  if isinstance(payload.get(key),list) and any(not isinstance(item,str) or not item.strip() for item in payload[key]):
   result["errors"].append("FIELD_ITEMS_NOT_NONEMPTY_STRINGS:"+key)
 if "primary_hypothesis" in payload and not isinstance(payload["primary_hypothesis"],str):
  result["errors"].append("FIELD_NOT_STRING:primary_hypothesis")
 elif "primary_hypothesis" in payload and not payload["primary_hypothesis"].strip():
  result["errors"].append("EMPTY_FIELD:primary_hypothesis")
 valid=set(evidence_ids or [])
 required_news=set(required_news_evidence_ids or [])
 refs=payload.get("source_evidence",[])
 referenced=set()
 if isinstance(refs,list):
  for ref in refs:
   if not isinstance(ref,dict):
    result["errors"].append("SOURCE_EVIDENCE_ITEM_NOT_OBJECT");continue
   rid=ref.get("evidence_id")
   if not isinstance(rid,str) or not rid.strip():result["errors"].append("INVALID_EVIDENCE_REF")
   elif rid not in valid:result["errors"].append("UNKNOWN_EVIDENCE_REF:"+rid)
   else:
    referenced.add(rid)
    description=ref.get("claim") or ref.get("description")
    if not isinstance(description,str) or not description.strip():result["errors"].append("SOURCE_EVIDENCE_DESCRIPTION_REQUIRED")
 for scenario in payload.get("scenarios",[]) if isinstance(payload.get("scenarios"),list) else []:
  if not isinstance(scenario,dict):
   result["errors"].append("SCENARIO_ITEM_NOT_OBJECT");continue
  for field in ("label","direction","time_horizon","trigger","invalidation"):
   if not isinstance(scenario.get(field),str) or not scenario[field].strip():result["errors"].append("SCENARIO_FIELD_REQUIRED:"+field)
  evidence=scenario.get("supporting_evidence_ids")
  if not isinstance(evidence,list):result["errors"].append("SCENARIO_EVIDENCE_IDS_NOT_LIST")
  elif any(not isinstance(ref,str) or ref not in valid for ref in evidence):result["errors"].append("SCENARIO_EVIDENCE_REF_INVALID")
  caveats=scenario.get("caveats")
  if not isinstance(caveats,list) or any(not isinstance(item,str) or not item.strip() for item in caveats):result["errors"].append("SCENARIO_CAVEATS_INVALID")
 if required_news and not referenced.intersection(required_news):
  result["errors"].append("REQUIRED_NEWS_EVIDENCE_NOT_CITED")
 if not payload.get("observed_facts") and not refs:
  if not payload.get("missing_data"):result["errors"].append("MISSING_DATA_REQUIRED_WITHOUT_EVIDENCE")
  if not payload.get("no_trade_conditions"):result["errors"].append("NO_TRADE_CONDITION_REQUIRED_WITHOUT_EVIDENCE")
 if observations_available and not payload.get("observed_facts"):
  result["errors"].append("AVAILABLE_MARKET_OBSERVATIONS_NOT_REPORTED")
 for forbidden in ("order","order_request","execution","broker_action","authorization_token"):
  if forbidden in payload:result["errors"].append("FORBIDDEN_FIELD:"+forbidden)
 if payload.get("probability") is not None:result["warnings"].append("PROBABILITY_REQUIRES_CALIBRATION_AND_VALIDATION")
 if not result["errors"]:result["status"]="VALIDATED_REVIEW_ONLY"
 return result
