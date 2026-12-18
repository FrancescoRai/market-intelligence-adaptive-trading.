"""Build an evidence-grounded market perception bundle for a local AI agent."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

REASONER_CONTEXT_CHAR_LIMIT=4500

def _encoded_size(value):
 return len(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str))

def _pick(value,keys):
 return {key:value[key] for key in keys if isinstance(value,dict) and key in value}

def _compact_feature(value):
 return _pick(value,("time","available_at","open","high","low","close","regime","atr_14","ema_20","ema_50","rsi_14","adx_14"))

def _compact_market_state(value,feature_limit=1,swing_limit=1):
 if not isinstance(value,dict):return value
 frames=value.get("timeframes") if isinstance(value.get("timeframes"),dict) else {}
 compact_frames={}
 for timeframe,row in sorted(frames.items()):
  if not isinstance(row,dict):continue
  features=row.get("features") if isinstance(row.get("features"),list) else []
  swings=row.get("confirmed_swings") if isinstance(row.get("confirmed_swings"),list) else []
  compact_frames[timeframe]={"latest_available_at":row.get("latest_available_at"),
   "latest_available_bar":row.get("latest_available_bar"),"latest_regime":row.get("latest_regime"),
   "features":[_compact_feature(item) for item in features[-feature_limit:] if isinstance(item,dict)],
   "confirmed_swings":[_pick(item,("event_type","pivot_time","confirmed_at","available_at","price","feature_version")) for item in swings[-swing_limit:] if isinstance(item,dict)],
   "omitted_feature_rows":max(0,len(features)-feature_limit),
   "omitted_confirmed_swings":max(0,len(swings)-swing_limit)}
 return {**_pick(value,("schema_version","instrument","as_of","status")),
  "timeframes":compact_frames}

def _compact_news(value,limit=8,summary_chars=280):
 if not isinstance(value,dict):return value
 items=value.get("items") if isinstance(value.get("items"),list) else []
 compact=[]
 for item in items[:limit]:
  if not isinstance(item,dict):continue
  row=_pick(item,("evidence_id","published_at","available_at"))
  for key,cap in (("publisher",80),("title",160)):
   text=item.get(key)
   if isinstance(text,str) and text:row[key]=text[:cap]+("…" if len(text)>cap else "")
  topics=item.get("topic_scope")
  if isinstance(topics,list):row["topic_scope"]=[str(topic)[:40] for topic in topics[:4]]
  summary=item.get("summary")
  if isinstance(summary,str) and summary:
   row["summary"]=summary[:summary_chars]
   if len(summary)>summary_chars:row["summary_truncated_chars"]=len(summary)-summary_chars
  compact.append(row)
 return {**_pick(value,("schema_version","status","as_of","instrument","item_count","excluded_future")),
  "items":compact,"omitted_items":max(0,len(items)-len(compact))}

def _compact_scenarios(value,limit=4,evidence_limit=4,text_chars=180):
 if not isinstance(value,dict):return value
 source_key="candidates" if isinstance(value.get("candidates"),list) else "items"
 rows=value.get(source_key) if isinstance(value.get(source_key),list) else []
 candidates=[]
 for row in rows[:limit]:
  if not isinstance(row,dict):continue
  evidence=row.get("evidence") if isinstance(row.get("evidence"),list) else []
  evidence_ids=row.get("evidence_ids") if isinstance(row.get("evidence_ids"),list) else []
  selected={**_pick(row,("scenario_id","direction","scenario_type","status","timeframe","regime","trigger","invalidation","probability","expiry"))}
  for key,val in list(selected.items()):
   if isinstance(val,str) and len(val)>text_chars:selected[key]=val[:text_chars]+"…"
   elif key in {"trigger","invalidation"} and isinstance(val,dict):
    detail=_pick(val,("condition","operator","level","price","value","description"))
    for field,field_value in list(detail.items()):
     if isinstance(field_value,str) and len(field_value)>text_chars:detail[field]=field_value[:text_chars]+"…"
    selected[key]=detail
  compact_evidence=[]
  for item in evidence[:evidence_limit]:
   if isinstance(item,dict):compact_evidence.append(_pick(item,("evidence_id","type","kind","summary","available_at","source")))
   elif isinstance(item,str):compact_evidence.append(item)
  candidates.append({**selected,"evidence":compact_evidence,"evidence_ids":evidence_ids[:evidence_limit],
   "omitted_evidence_count":max(0,len(evidence)-evidence_limit)+max(0,len(evidence_ids)-evidence_limit)})
 return {**_pick(value,("schema_version","instrument","as_of","candidate_count")),
  "candidates":candidates,"omitted_candidates":max(0,len(rows)-len(candidates)),
  "interpretation":"CONDITIONAL_SCENARIOS_NOT_TRADE_AUTHORIZATION"}

def _compact_ranking(value,limit=3):
 if not isinstance(value,dict):return value
 rows=value.get("ranked_candidates") if isinstance(value.get("ranked_candidates"),list) else []
 return {**_pick(value,("schema_version","as_of","candidate_count","ranking_method","interpretation","limitations")),
  "ranked_candidates":[_pick(row,("scenario_id","scenario_type","direction","timeframe","status","ranking_score","timeframe_alignment","quantitative_alignment","lifecycle_status")) for row in rows[:limit] if isinstance(row,dict)],
  "omitted_candidates":max(0,len(rows)-limit)}

def _compact_market_evidence(value):
 if not isinstance(value,dict):return value
 rows=value.get("timeframes") if isinstance(value.get("timeframes"),list) else []
 return {**_pick(value,("schema_version","instrument","as_of","directional_bias","directional_evidence_score","timeframe_coverage","timeframe_alignment_count","conflicting_timeframes","blockers","limitations")),
  "timeframes":[_pick(row,("timeframe","status","score","regime","reference_price","reference_bar_time","available_at","directional_efficiency","factor_conflict")) for row in rows if isinstance(row,dict)]}

def _compact_cycle_gates(value):
 if not isinstance(value,dict):return value
 gates=value.get("gates") if isinstance(value.get("gates"),list) else []
 return {**_pick(value,("schema_version","status","candidate_admission")),
  "blockers":value.get("blockers",[])[:8] if isinstance(value.get("blockers"),list) else [],
  "gates":[_pick(row,("gate","status","required")) for row in gates[:8] if isinstance(row,dict)],
  "omitted_gates":max(0,len(gates)-8)}

def _compact_global_context(value):
 if not isinstance(value,dict):return value
 domains=value.get("domains") if isinstance(value.get("domains"),list) else []
 return {**_pick(value,("schema_version","status","as_of","coverage","limitations")),
  "domains":[_pick(row,("domain","domain_id","status","evidence_count","available_at","reason")) for row in domains[:8] if isinstance(row,dict)],
  "omitted_domains":max(0,len(domains)-8)}

def _compact_multiscale(value,period_limit=1):
 if not isinstance(value,dict):return value
 periods=value.get("periods") if isinstance(value.get("periods"),dict) else {}
 selected={}
 for scale in ("daily","weekly","monthly"):
  rows=periods.get(scale) if isinstance(periods.get(scale),list) else []
  out=[]
  for row in rows[-period_limit:]:
   if not isinstance(row,dict):continue
   horizons=row.get("horizons") if isinstance(row.get("horizons"),dict) else {}
   compact_horizons={str(key):_pick(summary,("observation_count","directional_count","aligned_count",
    "misaligned_count","descriptive_error_rate","review_status")) for key,summary in horizons.items() if isinstance(summary,dict)}
   methods=row.get("methodology_reviews") if isinstance(row.get("methodology_reviews"),list) else []
   compact_methods=[_pick(item,("methodology","horizon_bars","observation_count",
    "misaligned_count","descriptive_error_rate","review_status")) for item in methods[:3] if isinstance(item,dict)]
   out.append({**_pick(row,("period_key","decision_count","trade_candidate_count","no_trade_count",
    "decisions_without_outcome_records","pending_outcome_count")),"horizons":compact_horizons,
    "methodology_reviews":compact_methods,"omitted_methodology_reviews":max(0,len(methods)-len(compact_methods))})
  selected[scale]={"periods":out,"omitted_periods":max(0,len(rows)-len(out))}
 return {**_pick(value,("schema_version","instrument","as_of","eligible_decision_count","visible_outcome_count",
  "excluded_record_count","learning_enabled","parameter_updates_permitted")),"periods":selected}

def _compact_daily_behavior(value):
 if not isinstance(value,dict):return value
 transitions=value.get("transitions") if isinstance(value.get("transitions"),dict) else {}
 compact={}
 for direction,row in transitions.items():
  if isinstance(row,dict):compact[direction]=_pick(row,("count","continued","reversed","flat_next","continuation_rate","reversal_rate","review_status"))
 return {**_pick(value,("schema_version","as_of","closed_daily_bars","skipped_count","learning_enabled","parameter_updates_permitted")),
  "transitions":compact}

def _compact_cftc_positioning(value):
 if not isinstance(value,dict):return None
 keys=("schema_version","status","instrument","report_key","report_type",
       "contract_market_code","contract_market_name","proxy_description","as_of",
       "record_count","archive_snapshot_count","excluded_future_snapshots",
       "interpretation","limitations")
 result={key:value.get(key) for key in keys if key in value}
 records=value.get("records")
 if isinstance(records,list):result["records"]=records[-12:]
 if isinstance(value.get("issues"),list):result["issues"]=value["issues"][:5]
 return result

def _compact_macro_context_status(value):
 if not isinstance(value,dict):return value
 result=_pick(value,("status","reason","as_of","age_seconds","node_count","edge_count","scope"))
 actuals=value.get("actual_observations")
 if isinstance(actuals,list):
  result["actual_observation_count"]=len(actuals)
  result["actual_observations"]=[_pick(row,("evidence_id","node_id","event_id","metric_id","value","unit",
   "reference_period","release_stage","seasonal_adjustment","rate_basis","available_at",
   "release_verification_id","source_evidence_sha256","source_reference"))
   for row in actuals[:4] if isinstance(row,dict)]
 upcoming=value.get("upcoming_release_events")
 if isinstance(upcoming,list):
  result["upcoming_release_events"]=[_pick(row,("event_id","event_title","provider","scheduled_at",
   "scheduled_timezone","available_at","source_id","event_status"))
   for row in upcoming[:4] if isinstance(row,dict)]
 return result

def _compact_prior_reviews(value):
 if not isinstance(value,dict):return value
 def short(item,limit):return item[:limit]+"…" if isinstance(item,str) and len(item)>limit else item
 reviews=[]
 for row in value.get("reviews",[])[:2] if isinstance(value.get("reviews"),list) else []:
  if not isinstance(row,dict):continue
  scenarios=[]
  for item in row.get("scenarios",[])[:2] if isinstance(row.get("scenarios"),list) else []:
   if isinstance(item,dict):scenarios.append({"label":short(item.get("label"),60),"direction":item.get("direction"),"time_horizon":short(item.get("time_horizon"),60)})
  reviews.append({**_pick(row,("as_of","status")),"primary_hypothesis":short(row.get("primary_hypothesis"),160),"scenarios":scenarios,
   "observed_facts":[short(x,80) for x in row.get("observed_facts",[])[:1]],"alternative_hypotheses":[short(x,80) for x in row.get("alternative_hypotheses",[])[:1]],
   "uncertainties":[short(x,80) for x in row.get("uncertainties",[])[:1]]})
 return {**_pick(value,("schema_version","instrument","as_of","review_count","learning_enabled","parameter_updates_permitted")),"reviews":reviews}

def _compact_local_review_outcomes(value):
 if not isinstance(value,dict):return value
 def short(item,limit):return item[:limit]+"…" if isinstance(item,str) and len(item)>limit else item
 outcomes=value.get("outcomes") if isinstance(value.get("outcomes"),list) else []
 summary={}
 for horizon in value.get("horizon_bars",[]):
  rows=[row for row in outcomes if isinstance(row,dict) and row.get("horizon_bars")==horizon and row.get("status")=="MATURE"]
  aligned=sum(row.get("alignment") is True for row in rows)
  summary[str(horizon)]={"mature_count":len(rows),"aligned_count":aligned,"misaligned_count":len(rows)-aligned}
 recent=[]
 for row in outcomes[-4:]:
  if isinstance(row,dict):
   recent.append({**_pick(row,("review_as_of","scenario_direction","horizon_bars","status","alignment","directional_return")),"scenario_label":short(row.get("scenario_label"),100)})
 return {**_pick(value,("schema_version","as_of","diagnostic_timeframe","interpretation","learning_enabled","parameter_updates_permitted")),
  "horizon_bars":value.get("horizon_bars",[]),"summary_by_horizon":summary,"recent_outcomes":recent,
  "skipped_count":len(value.get("skipped",[])) if isinstance(value.get("skipped"),list) else 0}

def _compact_knowledge(rows,limit=6,text_chars=480):
 output=[]
 for item in rows[:limit]:
  if not isinstance(item,dict):continue
  row={k:item.get(k) for k in ("evidence_id","document_id","title","kind","concept_id","page_start","page_end",
   "methodology","verified","available_at","source_quote_hash","source","source_group","source_type",
   "bias","strength","description","extraction_status") if k in item}
  for key,value in list(row.items()):
   if isinstance(value,str) and len(value)>160:row[key]=value[:160]+"…"
  text=item.get("text")
  if isinstance(text,str):
   row["text"]=text[:text_chars]
   if len(text)>text_chars:row["text_truncated_chars"]=len(text)-text_chars
  output.append(row)
 return output

def _collect_visible_evidence_ids(value):
 found=set()
 def visit(item):
  if isinstance(item,dict):
   for key,val in item.items():
    if key in {"evidence_id","node_id"} and isinstance(val,str) and val.strip():found.add(val)
    elif key in {"evidence_ids","source_evidence","counter_evidence_ids"} and isinstance(val,list):
     found.update(x for x in val if isinstance(x,str) and x.strip())
    else:visit(val)
  elif isinstance(item,list):
   for child in item:visit(child)
 visit(value)
 return sorted(found)

def build_compact_reasoner_context(perception,*,max_chars=REASONER_CONTEXT_CHAR_LIMIT):
 """Create a bounded, cutoff-aware model view; the full audit packet stays untouched."""
 if not isinstance(perception,dict):raise ValueError("perception must be an object")
 market_state=perception.get("market_state")
 news=perception.get("news_evidence")
 knowledge=perception.get("knowledge_evidence") if isinstance(perception.get("knowledge_evidence"),list) else []
 def build(feature_limit,news_limit,knowledge_limit,scenario_limit=4,evidence_limit=4,summary_chars=280):
  context={"schema_version":"local-reasoner-context/0.1.0","cutoff":perception.get("cutoff"),
   "instrument":perception.get("instrument"),"market_state":_compact_market_state(market_state,feature_limit=feature_limit),
   "market_vision":_pick(perception.get("market_vision"),("schema_version","status","instrument","as_of","bias","directional_bias","summary","timeframes","coverage","contradictions","uncertainties","limitations")),
   "thesis":_pick(perception.get("thesis"),("schema_version","instrument","as_of","market_directional_bias","evidence_quality_class","timeframe_alignment_ratio","timeframes","supporting_evidence","conflicts","uncertainties","limitations")),
   "market_evidence":_compact_market_evidence(perception.get("market_evidence")),
   "evidence_ledger":_pick(perception.get("evidence_ledger"),("schema_version","status","as_of","dominant_direction","cross_group_conflict","record_directional_counts","source_group_directional_support","limitations")),
   "scenarios":_compact_scenarios(perception.get("scenarios"),limit=scenario_limit,evidence_limit=evidence_limit),"scenario_priority":_pick(perception.get("scenario_priority"),("schema_version","as_of","aggregate_bias","aggregate_score","alignment_count","conflict_count","coverage","limitations")),
   "scenario_ranking":_compact_ranking(perception.get("scenario_ranking")),"forecast_summary":_pick(perception.get("forecasts"),("schema_version","as_of","forecast_count","status","limitations")),
   "decision":_pick(perception.get("decision"),("schema_version","classification","direction","status","reason_codes","selected_scenario_id","as_of")),
   "market_decision":_pick(perception.get("market_decision"),("schema_version","classification","direction","status","reason_codes","selected_scenario_id","as_of")),
   "cycle_gate_summary":_compact_cycle_gates(perception.get("cycle_gate_summary")),
   "quality_veto":_pick(perception.get("quality_veto"),("status","blockers","warnings","reason_codes")),
   "context_freshness":_pick(perception.get("context_freshness"),("status","blockers","warnings","timeframes")),
   "event_risk":_pick(perception.get("event_risk"),("status","events","blockers","warnings","reason_codes","limitations")),
   "methodology_coverage":_pick(perception.get("methodology_coverage"),("status","coverage","covered_methodologies","missing_methodologies","conflicts","limitations")),
   "global_market_context":_compact_global_context(perception.get("global_market_context")),
   "cross_domain_relationships":perception.get("cross_domain_relationships"),
   "macro_context_status":_compact_macro_context_status(perception.get("macro_context_status")),
   "macro_evidence_graph":_pick(perception.get("macro_evidence_graph"),("schema_version","scope","status","as_of","node_count","edge_count","nodes","edges","limitations")),
   "multiscale_analysis_memory":_compact_multiscale(perception.get("multiscale_analysis_memory")),
   "prior_local_review_history":_compact_prior_reviews(perception.get("prior_local_review_history")),
   "local_review_scenario_outcomes":_compact_local_review_outcomes(perception.get("local_review_scenario_outcomes")),
   "daily_behavior_study":_compact_daily_behavior(perception.get("daily_behavior_study")),
   "news_evidence":_compact_news(news,limit=news_limit,summary_chars=summary_chars),
   "options_evidence":_pick(perception.get("options_evidence"),("schema_version","status","instrument","as_of","source","venue","product","expiry_coverage","positioning_interpretation","dealer_side","gex_status","summary","limitations")),
   "cftc_positioning":_compact_cftc_positioning(perception.get("cftc_positioning")),
   "decision_feedback_summary":_pick(perception.get("decision_feedback_summary"),("schema_version","status","as_of","record_count","mature_count","immature_count","summary","limitations")),
   "decision_error_taxonomy":_pick(perception.get("decision_error_taxonomy"),("schema_version","status","as_of","record_count","categories","limitations")),
   "decision_methodology_attribution":_pick(perception.get("decision_methodology_attribution"),("schema_version","status","as_of","decision_count","group_count","records","limitations")),
   "research_telemetry_summary":_pick(perception.get("research_telemetry"),("schema_version","status","issue_count","priority_issues","coverage","limitations")),
   "knowledge_evidence":_compact_knowledge(knowledge,limit=knowledge_limit),
   "source_digest":perception.get("source_digest"),
   "compression":{"feature_rows_per_timeframe":feature_limit,"news_items":min(news_limit,len(news.get("items",[]))) if isinstance(news,dict) and isinstance(news.get("items"),list) else 0,
    "knowledge_items":min(knowledge_limit,len(knowledge)),"full_perception_hash":perception.get("bundle_hash")}}
  context["evidence_registry"]=_collect_visible_evidence_ids(context)
  context["context_char_count"]=_encoded_size(context)
  return context
 attempts=((3,6,6,4,4,280),(2,5,4,4,3,200),(1,3,2,3,2,120),(1,2,1,2,1,80),(1,1,1,1,1,60))
 context=None
 for feature_limit,news_limit,knowledge_limit,scenario_limit,evidence_limit,summary_chars in attempts:
  context=build(feature_limit,news_limit,knowledge_limit,scenario_limit,evidence_limit,summary_chars)
  if context["context_char_count"]<=max_chars:return context
 if context["context_char_count"]>max_chars:
  for key in ("decision_methodology_attribution","research_telemetry_summary","cross_domain_relationships","macro_evidence_graph","decision_error_taxonomy","decision_feedback_summary","daily_behavior_study","scenario_ranking","scenario_priority","event_risk","global_market_context","market_vision","methodology_coverage","market_evidence","thesis","evidence_ledger","forecast_summary","options_evidence","cftc_positioning","cycle_gate_summary","quality_veto","context_freshness","market_decision","decision","source_digest","knowledge_evidence"):
   context.pop(key,None)
   context["compression"]["omitted_section_count"]=context["compression"].get("omitted_section_count",0)+1
   context["evidence_registry"]=_collect_visible_evidence_ids(context)
   context["context_char_count"]=_encoded_size(context)
   if context["context_char_count"]<=max_chars:return context
 raise ValueError("compact reasoner context exceeds configured character limit")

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
 "decision_memory_history":runtime_packet.get("decision_memory_history"),"decision_outcome_attribution":runtime_packet.get("decision_outcome_attribution"),"multiscale_analysis_memory":runtime_packet.get("multiscale_analysis_memory"),"prior_local_review_history":runtime_packet.get("prior_local_review_history"),"local_review_scenario_outcomes":runtime_packet.get("local_review_scenario_outcomes"),"daily_behavior_study":runtime_packet.get("daily_behavior_study"),"news_evidence":runtime_packet.get("news_evidence"),"options_evidence":runtime_packet.get("options_evidence"),"cftc_positioning":runtime_packet.get("cftc_positioning"),
 "decision_feedback_summary":runtime_packet.get("decision_feedback_summary"),"decision_error_taxonomy":runtime_packet.get("decision_error_taxonomy"),
 "decision_methodology_attribution":runtime_packet.get("decision_methodology_attribution"),"descriptive_feedback":runtime_packet.get("descriptive_feedback"),
 "decision_feedback":runtime_packet.get("decision_feedback"),"research_telemetry":runtime_packet.get("research_telemetry"),"review":runtime_packet.get("review"),
 "knowledge_evidence":rows,"source_digest":source_digest,"limitations":["This bundle is an evidence pack for a local model, not an autonomous trading instruction.","Knowledge excerpts are source-grounded only to the extent their provenance and extraction status are supplied.","Model-generated interpretation must distinguish facts, source claims, inference and uncertainty.","No execution, order submission or authorization is supported."]}
 digest=hashlib.sha256(json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str).encode()).hexdigest()
 bundle["bundle_hash"]=digest;bundle["execution_authorized"]=False;bundle["order_submission_allowed"]=False
 return bundle

def render_local_agent_system_brief(perception):
 return """You are the local Market Intelligence analyst. Analyze the market, not just indicator values.
Use only the supplied evidence pack. Separate observed facts, source-derived rules, interpretations, hypotheses, forecasts and uncertainty. Do not invent unavailable data, sources, prices, probabilities or citations. Assess competing hypotheses, multi-timeframe structure, macro/intermarket context, methodology conflicts, catalysts, invalidation, risk and no-trade conditions. Explain what evidence would change your view. Prior local reviews are model outputs, not facts; compare their thesis with the independently supplied market outcome memory and say when the prior view was unsupported or wrong.

When daily, weekly and monthly historical analysis memory is supplied, report sample size, horizon, regime and limitations. When prior local scenario outcome probes are supplied, compare prior scenario direction with observed H1 closes and state their sample and fixed diagnostic horizon; these are directional probes, not execution results or proof of model skill. An 80% error alert requests human diagnosis; it never permits automatic methodology replacement or parameter tuning. Daily continuation/reversal frequencies are descriptive only and require sample counts. Macro actuals must cite their evidence ID and state metric, period, release stage and MIATS availability; a publisher-declared release time is separate from system first-seen time, and an external/unverified calendar link must be identified. News items are unverified publisher claims: distinguish event time from first-seen time and disclose missing/stale sources. For options, state venue/product/expiry/coverage; OI is not dealer positioning, Greeks require the declared model, and unknown dealer side means no observed GEX/gamma flip claim. CFTC/COT categories are reported aggregate futures positions, not individual intent or spot/CFD positions; keep the futures-market proxy and MIATS first-seen availability visible, and do not infer publication time from report date. Historical outcomes are market observations, not trades or P&L. Never claim calibrated probabilities without supplied calibration evidence. Review only: never place orders, authorize execution or imply certainty.

Return exactly one JSON object with exactly these top-level fields and types. Do not wrap it in Markdown or add an outer `analysis` property:
{"observed_facts":[],"source_evidence":[],"primary_hypothesis":"","alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],"missing_data":[],"no_trade_conditions":[],"what_would_change_view":[]}
Use arrays for every field except `primary_hypothesis`, which is a string. Each source_evidence item must be an object containing an `evidence_id` copied exactly from supplied evidence; if none is supplied, return an empty array. Never fabricate evidence IDs. Each scenario item should include a label, direction or UNKNOWN, time horizon, trigger, invalidation, supporting evidence IDs and caveats. Use UNKNOWN/INSUFFICIENT_DATA where the evidence does not support a conclusion. Do not include order, execution, broker_action, authorization_token or live-trading instructions.

EVIDENCE PACK (JSON):
"""+json.dumps(perception,ensure_ascii=False,sort_keys=True,default=str)
