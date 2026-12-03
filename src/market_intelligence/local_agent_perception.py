"""Build an evidence-grounded market perception bundle for a local AI agent."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

def build_local_agent_perception(*,runtime_packet,knowledge_evidence=None,source_digest=None,as_of=None):
 cutoff=as_of or runtime_packet.get("as_of") or datetime.now(timezone.utc).isoformat()
 knowledge=knowledge_evidence if isinstance(knowledge_evidence,list) else []
 # Keep supplied evidence intact but cap context and explicitly preserve provenance fields.
 rows=[]
 for item in knowledge[:250]:
  if not isinstance(item,dict):continue
  rows.append({k:item.get(k) for k in ("evidence_id","document_id","title","kind","concept_id","text","page_start","page_end","methodology","verified","available_at","source_quote_hash","source","source_group","source_type","bias","strength","description","extraction_status") if k in item})
 bundle={"schema_version":"local-agent-perception/0.8.0","cutoff":cutoff,"instrument":runtime_packet.get("instrument"),
 "market_state":runtime_packet.get("context"),"market_vision":runtime_packet.get("market_vision"),"thesis":runtime_packet.get("thesis"),
 "market_evidence":runtime_packet.get("market_evidence"),"evidence_ledger":runtime_packet.get("evidence_ledger"),
 "scenarios":runtime_packet.get("scenarios"),"scenario_priority":runtime_packet.get("scenario_prioritization"),
 "scenario_ranking":runtime_packet.get("scenario_ranking"),"scenario_lifecycle":runtime_packet.get("scenario_lifecycle"),
 "scenario_lifecycle_bundle":runtime_packet.get("scenario_lifecycle_bundle"),"forecasts":runtime_packet.get("conditional_forecasts"),"forecast_ledger":runtime_packet.get("forecast_ledger"),
 "scenario_forecast_linkage":runtime_packet.get("scenario_forecast_linkage"),"scenario_outcome_attribution":runtime_packet.get("scenario_outcome_attribution"),
 "scenario_attribution_cohorts":runtime_packet.get("scenario_attribution_cohorts"),"scenario_regime_cohorts":runtime_packet.get("scenario_regime_cohorts"),
 "scenario_selection_audit":runtime_packet.get("scenario_selection_audit"),"forecast_outcomes":runtime_packet.get("forecast_outcomes"),
 "forecast_evaluation":runtime_packet.get("forecast_evaluation"),"market_decision":runtime_packet.get("market_decision_assessment"),
 "decision":runtime_packet.get("decision_assessment"),"cycle_gate_summary":runtime_packet.get("cycle_gate_summary"),
 "risk_review":runtime_packet.get("risk_review"),"risk_constrained_disposition":runtime_packet.get("risk_constrained_disposition"),
 "quality_veto":runtime_packet.get("quality_veto"),"context_freshness":runtime_packet.get("context_freshness"),
 "event_risk":runtime_packet.get("event_risk"),"event_reaction_study":runtime_packet.get("event_reaction_study"),
 "methodology_coverage":runtime_packet.get("methodology_coverage"),"portfolio_risk_guard":runtime_packet.get("portfolio_risk_guard"),
 "portfolio_stress":runtime_packet.get("portfolio_stress"),"decision_memory":runtime_packet.get("decision_memory"),
 "global_market_context":runtime_packet.get("global_market_context"),"cross_domain_relationships":runtime_packet.get("cross_domain_relationships"),
 "macro_context_status":runtime_packet.get("macro_context_status"),"macro_evidence_graph":runtime_packet.get("macro_evidence_graph"),
 "decision_memory_history":runtime_packet.get("decision_memory_history"),"decision_outcome_attribution":runtime_packet.get("decision_outcome_attribution"),"multiscale_analysis_memory":runtime_packet.get("multiscale_analysis_memory"),"daily_behavior_study":runtime_packet.get("daily_behavior_study"),"news_evidence":runtime_packet.get("news_evidence"),"options_evidence":runtime_packet.get("options_evidence"),
 "decision_feedback_summary":runtime_packet.get("decision_feedback_summary"),"decision_error_taxonomy":runtime_packet.get("decision_error_taxonomy"),
 "decision_methodology_attribution":runtime_packet.get("decision_methodology_attribution"),"descriptive_feedback":runtime_packet.get("descriptive_feedback"),
 "decision_feedback":runtime_packet.get("decision_feedback"),"research_telemetry":runtime_packet.get("research_telemetry"),"review":runtime_packet.get("review"),
 "knowledge_evidence":rows,"source_digest":source_digest,"limitations":["This bundle is an evidence pack for a local model, not an autonomous trading instruction.","Knowledge excerpts are source-grounded only to the extent their provenance and extraction status are supplied.","Model-generated interpretation must distinguish facts, source claims, inference and uncertainty.","No execution, order submission or authorization is supported."]}
 digest=hashlib.sha256(json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str).encode()).hexdigest()
 bundle["bundle_hash"]=digest;bundle["execution_authorized"]=False;bundle["order_submission_allowed"]=False
 return bundle

def render_local_agent_system_brief(perception):
 return """You are the local Market Intelligence analyst. Analyze the market, not just indicator values.
Use only the supplied evidence pack. Separate observed facts, source-derived rules, interpretations, hypotheses, forecasts and uncertainty. Do not invent unavailable data, sources, prices, probabilities or citations. Assess competing hypotheses, multi-timeframe structure, macro/intermarket context, methodology conflicts, catalysts, invalidation, risk and no-trade conditions. Explain what evidence would change your view.

When daily, weekly and monthly historical analysis memory is supplied, report sample size, horizon, regime and limitations. An 80% error alert requests human diagnosis; it never permits automatic methodology replacement or parameter tuning. Daily continuation/reversal frequencies are descriptive only and require sample counts. News items are unverified publisher claims: distinguish event time from first-seen time and disclose missing/stale sources. For options, state venue/product/expiry/coverage; OI is not dealer positioning, Greeks require the declared model, and unknown dealer side means no observed GEX/gamma flip claim. Historical outcomes are market observations, not trades or P&L. Never claim calibrated probabilities without supplied calibration evidence. Review only: never place orders, authorize execution or imply certainty.

Return exactly one JSON object with exactly these top-level fields and types. Do not wrap it in Markdown or add an outer `analysis` property:
{"observed_facts":[],"source_evidence":[],"primary_hypothesis":"","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":[],"no_trade_conditions":[],"what_would_change_view":[]}
Use arrays for every field except `primary_hypothesis`, which is a string. Each source_evidence item must be an object containing an `evidence_id` copied exactly from supplied evidence; if none is supplied, return an empty array. Never fabricate evidence IDs. Each scenario item should include a label, direction or UNKNOWN, time horizon, trigger, invalidation, supporting evidence IDs and caveats. Use UNKNOWN/INSUFFICIENT_DATA where the evidence does not support a conclusion. Do not include order, execution, broker_action, authorization_token or live-trading instructions.

EVIDENCE PACK (JSON):
"""+json.dumps(perception,ensure_ascii=False,sort_keys=True,default=str)
