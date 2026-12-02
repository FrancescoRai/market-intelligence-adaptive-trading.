"""Systemwide, cutoff-consistent supervisory context compiler for MIATS local AI."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
SCHEMA="systemwide-operational-brief/0.1.0"
def _same_time(a,b):
 try:
  x=datetime.fromisoformat(str(a).replace("Z","+00:00"));y=datetime.fromisoformat(str(b).replace("Z","+00:00"))
  if x.tzinfo is None or x.utcoffset() is None or y.tzinfo is None or y.utcoffset() is None:return False
  return x.astimezone(timezone.utc)==y.astimezone(timezone.utc)
 except (TypeError,ValueError):return False
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def compile_systemwide_operational_brief(*,perception,consciousness,decision_context=None,historical_context=None,opportunity_context=None,order_intents=None,portfolio_context=None,knowledge_context=None,operator_objectives=None):
 if not isinstance(perception,dict) or not isinstance(consciousness,dict):raise ValueError("perception and consciousness packets required")
 cut_p=perception.get("cutoff") or perception.get("as_of");cut_c=consciousness.get("as_of")
 if not cut_p or not cut_c:raise ValueError("cutoff missing")
 if not _same_time(cut_p,cut_c):raise ValueError("perception/consciousness cutoff mismatch")
 inst_p=perception.get("instrument");inst_c=consciousness.get("instrument")
 if inst_p and inst_c and str(inst_p).upper()!=str(inst_c).upper():raise ValueError("instrument mismatch")
 posture=consciousness.get("system_posture","UNKNOWN")
 blockers=list(consciousness.get("blockers",[]));warnings=list(consciousness.get("warnings",[]))
 # Verify supplied bundles are cutoff-bound if they advertise timestamps.
 side={"decision_context":decision_context,"historical_context":historical_context,"opportunity_context":opportunity_context,"portfolio_context":portfolio_context,"knowledge_context":knowledge_context}
 stale=[];future=[]
 for name,b in side.items():
  if not isinstance(b,dict):continue
  t=b.get("as_of",b.get("cutoff"))
  if t and not _same_time(t,cut_p):stale.append(name+":CUTOFF_MISMATCH")
  if b.get("execution_authorized") is True or b.get("order_submission_allowed") is True: blockers.append(name+":UNSAFE_AUTHORIZATION_FLAG")
 if stale:blockers.extend(stale)
 order_rows=[]
 for x in (order_intents or []):
  if not isinstance(x,dict):continue
  if x.get("execution_authorized") is True or x.get("broker_submission_allowed") is True:blockers.append("ORDER_INTENT_UNSAFE_AUTHORIZATION_FLAG")
  order_rows.append({k:x.get(k) for k in ("intent_id","instrument","side","created_at","decision_id","scenario_id","order_type","quantity","limit_price","stop_price","target_price","expiry","status","version","intent_hash") if k in x})
 if posture=="BLOCKED":blockers.append("CONSCIOUSNESS_BLOCKED")
 state="BLOCKED" if blockers else "LIMITED" if posture!="COHERENT" or warnings else "COHERENT"
 mandate=["Analyze the whole market and MIATS state, not just indicator signals.","Separate source-backed facts from interpretation, hypotheses, forecasts and unknowns.","Compare competing scenarios and multi-timeframe, macro, cross-asset, positioning, volatility, liquidity, event and methodology context where supplied.","Review candidate/opportunity and order-intent lifecycle without assuming order submission or fills.","Use historical feedback only when cutoff-consistent; never infer causal efficacy from descriptive cohorts.","Explicitly consider abstention, wait, cancel, invalidate and reassess dispositions.","Identify contradictory evidence, missing sources, stale inputs, data quality and knowledge gaps.","Recommend concrete next analytical or system action and explain why it has higher value.","Do not invent market data, source provenance, order fills, probabilities, portfolio state or model capabilities.","Never change risk controls, settings, methodology rules or execute orders autonomously."]
 output={"schema_version":SCHEMA,"instrument":str(inst_p or inst_c or "").upper(),"as_of":cut_p,"system_posture":state,"underlying_posture":posture,"blockers":sorted(set(blockers)),"warnings":sorted(set(warnings)),"perception":perception,"operational_consciousness":consciousness,"decision_context":decision_context,"historical_context":historical_context,"opportunity_context":opportunity_context,"order_intents":order_rows,"portfolio_context":portfolio_context,"knowledge_context":knowledge_context,"operator_objectives":operator_objectives or [],
 "mandate":mandate,"expected_analysis_sections":["system_state_and_attention","market_facts_and_evidence","multi_timeframe_read","macro_and_intermarket_read","market_structure_and_methodology_evidence","scenario_comparison_and_triggers","forecast_review_and_uncertainty","opportunity_review","order_intent_administrative_review","portfolio_context_and_conflicts","historical_context_and_limits","no_trade_or_abstention_conditions","data_knowledge_gaps","view_invalidation_and_reassessment_triggers","priority_next_actions","human_escalations"],
 "policy":{"analysis_allowed":state!="BLOCKED","order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False,"autonomous_settings_change_allowed":False,"autonomous_methodology_change_allowed":False,"deterministic_gates_override_model":True},
 "limitations":["Context compiler only; does not invoke a local model.","Cutoff consistency is checked for bundles advertising an as_of/cutoff.","Historical cohorts remain descriptive, not predictive.","Order intents are administrative artifacts and are not broker orders."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 output["brief_hash"]=_hash(output);return output
