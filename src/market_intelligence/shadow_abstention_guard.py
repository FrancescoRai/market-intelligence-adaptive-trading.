"""Fail-closed abstention gate for shadow decision classifications."""
from __future__ import annotations
import hashlib, json

def _hash(x):
 return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def apply_shadow_abstention_guard(decision,*,evidence,quality_veto,freshness,event_risk,scenario_ranking,lifecycle_by_scenario=None):
 reasons=[];lifecycle_by_scenario=lifecycle_by_scenario or {}
 if quality_veto.get("status")=="BLOCKED":reasons.append("QUALITY_VETO_BLOCKED")
 if freshness.get("status")=="BLOCKED":reasons.append("CONTEXT_FRESHNESS_BLOCKED")
 if event_risk.get("status")=="BLOCKED":reasons.append("EVENT_RISK_BLOCKED")
 if evidence.get("directional_bias") not in {"BULLISH","BEARISH"}:reasons.append("DIRECTIONAL_BIAS_UNAVAILABLE")
 ranked=scenario_ranking.get("ranked_candidates",[])
 selected=decision.get("selected_scenario_id")
 chosen=next((x for x in ranked if x.get("scenario_id")==selected),None)
 original=decision.get("classification")
 candidate=original=="TRADE_CANDIDATE"
 if candidate and not selected:reasons.append("SELECTED_SCENARIO_ID_MISSING")
 if candidate and chosen is None:reasons.append("SELECTED_SCENARIO_MISSING_FROM_RANKING")
 if chosen and chosen.get("ranking_score") is None:reasons.append("SCENARIO_RANKING_SCORE_MISSING")
 if chosen and chosen.get("ranking_score",0)<25:reasons.append("SCENARIO_RANKING_SCORE_BELOW_ABSTENTION_FLOOR")
 if chosen and chosen.get("direction")!=decision.get("direction"):reasons.append("DECISION_RANKING_DIRECTION_MISMATCH")
 if chosen and chosen.get("direction")!=evidence.get("directional_bias"):reasons.append("SCENARIO_EVIDENCE_DIRECTION_MISMATCH")
 if candidate and decision.get("direction") not in {"BULLISH","BEARISH"}:reasons.append("DECISION_DIRECTION_INVALID")
 lifecycle=lifecycle_by_scenario.get(str(selected),{}) if selected else {}
 lifecycle_status=lifecycle.get("status")
 if isinstance(lifecycle.get("outcome"),dict):lifecycle_status=lifecycle["outcome"].get("status")
 if candidate and not lifecycle:reasons.append("SCENARIO_LIFECYCLE_MISSING")
 if candidate and not lifecycle_status:reasons.append("SCENARIO_LIFECYCLE_STATUS_MISSING")
 if lifecycle_status in {"INVALIDATED","EXPIRED","ERROR"}:reasons.append("SCENARIO_LIFECYCLE_UNAVAILABLE")
 result=dict(decision)
 if reasons and candidate:
  result["original_selected_scenario_id"]=selected
  result["original_direction"]=decision.get("direction")
  result["classification"]="DEFER";result["direction"]=None;result["selected_scenario_id"]=None;result["selected_scenario_priority"]=None
  result["rationale"]="Abstention guard suppresses candidate classification due to unresolved review conditions."
  result["risk_review_required"]=False;result["risk_review_status"]="NOT_REQUIRED_ABSTAINED"
 result["abstention_guard"]={"schema_version":"shadow-abstention/0.3.0","abstained":bool(reasons),"reason_codes":sorted(set(reasons)),"original_classification":original,"resulting_classification":result.get("classification"),"original_selected_scenario_id":selected,"original_direction":decision.get("direction"),"selected_scenario_score":chosen.get("ranking_score") if chosen else None,"lifecycle_status":lifecycle_status,"review_only":True}
 result["execution_authorized"]=False;result["order_submission_allowed"]=False;result["live_trading_enabled"]=False
 result["decision_hash"]=_hash(result);return result
