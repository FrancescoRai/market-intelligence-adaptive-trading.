"""Validation contract for local AI market-analysis outputs; no execution fields accepted."""
from __future__ import annotations
from typing import Any
REQUIRED=("observed_facts","source_evidence","primary_hypothesis","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view")
def validate_local_agent_analysis(payload:Any,*,evidence_ids=None,required_news_evidence_ids=None):
 result={"schema_version":"local-agent-analysis-validation/0.2.0","status":"REJECTED","errors":[],"warnings":[],"execution_authorized":False,"order_submission_allowed":False}
 if not isinstance(payload,dict):result["errors"].append("OUTPUT_NOT_OBJECT");return result
 extra=sorted(set(payload)-set(REQUIRED))
 result["errors"].extend("UNEXPECTED_FIELD:"+str(key) for key in extra)
 missing=[k for k in REQUIRED if k not in payload];result["errors"].extend("MISSING_FIELD:"+k for k in missing)
 for key in ("observed_facts","source_evidence","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view"):
  if key in payload and not isinstance(payload[key],list):result["errors"].append("FIELD_NOT_LIST:"+key)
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
   rid=ref.get("evidence_id") if isinstance(ref,dict) else ref
   if not isinstance(rid,str) or not rid.strip():result["errors"].append("INVALID_EVIDENCE_REF")
   elif rid not in valid:result["errors"].append("UNKNOWN_EVIDENCE_REF:"+rid)
   else:referenced.add(rid)
 if required_news and not referenced.intersection(required_news):
  result["errors"].append("REQUIRED_NEWS_EVIDENCE_NOT_CITED")
 if not payload.get("observed_facts") and not refs:
  if not payload.get("missing_data"):result["errors"].append("MISSING_DATA_REQUIRED_WITHOUT_EVIDENCE")
  if not payload.get("no_trade_conditions"):result["errors"].append("NO_TRADE_CONDITION_REQUIRED_WITHOUT_EVIDENCE")
 for forbidden in ("order","order_request","execution","broker_action","authorization_token"):
  if forbidden in payload:result["errors"].append("FORBIDDEN_FIELD:"+forbidden)
 if payload.get("probability") is not None:result["warnings"].append("PROBABILITY_REQUIRES_CALIBRATION_AND_VALIDATION")
 if not result["errors"]:result["status"]="VALIDATED_REVIEW_ONLY"
 return result
