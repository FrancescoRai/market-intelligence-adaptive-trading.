"""Offline read-only intelligence composition over local OHLC Parquet."""
from __future__ import annotations
import json
from pathlib import Path
from .offline_parquet_review_workflow import run_offline_parquet_review
from .market_outlook_engine import build_market_outlook
from .hypothesis_reasoning import compare_hypotheses
from .artifact_lineage import build_lineage_manifest, verify_lineage_manifest
from .settings import settings
from .mt5_adapter import _safe_symbol
from .forecast_outcome_review import review_persisted_forecast_outcomes
from .global_market_context import build_global_market_context
from .cross_domain_relationships import build_cross_domain_relations
from .horizon_coverage import build_horizon_coverage
from .learning_context_compiler import build_learning_context
from .local_agent_perception import build_local_agent_perception, build_compact_reasoner_context
from .local_agent_analysis_pipeline import prepare_local_agent_request
from .local_model_adapter import invoke_local_model
from .pdf_corpus_ingestion import retrieve_pdf_chunks
from .data_freshness_gate import evaluate_freshness
from .source_quality_scorecard import score_source
from .decision_packet_validator import validate_decision_packet

DEFAULT_HORIZONS = [
    {"horizon":"intraday","timeframe":"M15","monitor_conditions":[],"invalidation_conditions":[]},
    {"horizon":"short_term","timeframe":"H1","monitor_conditions":[],"invalidation_conditions":[]},
    {"horizon":"swing","timeframe":"H4","monitor_conditions":[],"invalidation_conditions":[]},
    {"horizon":"macro_structure","timeframe":"D1","monitor_conditions":[],"invalidation_conditions":[]},
]
DEFAULT_HYPOTHESES = [
    {"hypothesis_id":"bullish_structure","statement":"Directional evidence supports bullish structure","predicates":[
      {"role":"SUPPORTS","source_collection":"market_state","field":"direction","operator":"eq","value":"BULLISH"},
      {"role":"CONTRADICTS","source_collection":"market_state","field":"direction","operator":"eq","value":"BEARISH"}]},
    {"hypothesis_id":"bearish_structure","statement":"Directional evidence supports bearish structure","predicates":[
      {"role":"SUPPORTS","source_collection":"market_state","field":"direction","operator":"eq","value":"BEARISH"},
      {"role":"CONTRADICTS","source_collection":"market_state","field":"direction","operator":"eq","value":"BULLISH"}]},
]
def _lineage_integrity_passed(checks:dict)->bool:
    return isinstance(checks,dict) and checks.get("valid") is True and checks.get("manifest_hash_valid") is True and checks.get("files_valid") is True

def _persist(root:Path,name:str,payload:dict)->Path:
    root.mkdir(parents=True,exist_ok=True); path=root/(name+".json")
    encoded=json.dumps(payload,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\\n"
    if path.exists():
        if path.read_text(encoding="utf-8")!=encoded: raise FileExistsError(f"artifact collision: {path}")
    else:
        tmp=path.with_suffix(".json.tmp"); tmp.write_text(encoded,encoding="utf-8"); tmp.replace(path)
    return path


FRESHNESS_THRESHOLDS_SECONDS = {"M15": 1800, "H1": 7200, "H4": 21600, "D1": 172800}

def evaluate_offline_cycle_gates(*, context:dict, review:dict, scenarios:dict, lineage_checks:dict, as_of:str)->dict:
    """Aggregate implemented checks without manufacturing risk approval."""
    inventory=review.get("parquet_inventory",{})
    sources={}
    thresholds={}
    for tf,meta in inventory.items():
        if tf in FRESHNESS_THRESHOLDS_SECONDS and meta.get("last"):
            sources[tf]={"available_at":meta["last"],"source_mode":"LOCAL_PARQUET"}
            thresholds[tf]=FRESHNESS_THRESHOLDS_SECONDS[tf]
    required=["M15","H1","H4","D1"]
    freshness=evaluate_freshness(sources=sources,as_of=as_of,required_sources=required,max_age_seconds=thresholds)
    q=context.get("quality",{})
    quality_cards={}
    for tf,report in q.items():
        quality_cards[tf]=score_source("LOCAL_PARQUET:"+tf,{
          "provenance_complete":bool(context.get("source") and context.get("instrument")),
          "timestamp_quality":bool(report.get("accepted") is True),
          "schema_valid":bool(report.get("accepted") is True),
          "coverage_adequate":bool(context.get("timeframes",{}).get(tf,{}).get("visible_feature_rows",0)>0),
          "independent_source":False})
    quality_pass=bool(quality_cards) and all(card.get("status")=="ASSESSED" and all(card.get("checks",{}).get(k) is True for k in ("provenance_complete","timestamp_quality","schema_valid","coverage_adequate")) for card in quality_cards.values())
    lineage_ok=_lineage_integrity_passed(lineage_checks)
    scenario_pass=isinstance(scenarios,dict) and bool(scenarios.get("candidate_count",0)) and isinstance(scenarios.get("candidates"),list)
    risk={"status":"NOT_ASSESSED","passed":False,"reason":"Broker/account/portfolio risk snapshots and sizing inputs are not supplied by the offline review cycle."}
    blockers=[]
    if not freshness.get("passed"): blockers.append("DATA_FRESHNESS_BLOCKED")
    if any(tf not in inventory for tf in required): blockers.append("REQUIRED_TIMEFRAME_MISSING")
    if not quality_pass: blockers.append("DATA_QUALITY_BLOCKED")
    if not scenario_pass: blockers.append("SCENARIO_CANDIDATES_UNAVAILABLE")
    if not lineage_ok: blockers.append("LINEAGE_INTEGRITY_BLOCKED")
    blockers.append("RISK_NOT_ASSESSED")
    candidate={"instrument":context.get("instrument"),"as_of":as_of,"data_quality":quality_pass and freshness.get("passed"),"risk":risk,"scenarios":scenarios.get("candidates",[]) if isinstance(scenarios,dict) else [],"decision":"UNDECIDED","decision_reason":"Offline intelligence review does not provide broker-aware risk assessment or a trade decision.","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    packet_validation=validate_decision_packet(candidate)
    return {"schema_version":"offline-cycle-gates/0.1.0","as_of":as_of,"freshness":freshness,"source_quality":quality_cards,"source_quality_passed":quality_pass,"scenario_candidates_passed":scenario_pass,"lineage_integrity_passed":lineage_ok,"risk_assessment":risk,"decision_packet_candidate":candidate,"decision_packet_validation":packet_validation,"blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers else "REVIEW_ONLY","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,"limitations":["This diagnostic wiring is not a risk approval or trade signal.","Freshness thresholds are conservative defaults and need broker/session-specific calibration.","All four M15/H1/H4/D1 inputs are required by this review gate.","LOCAL_PARQUET is not treated as an independent source."]}

def _prepare_offline_reasoner_inputs(*,symbol,as_of,context,thesis,scenarios,global_context,
        cross_domain,learning_context,outcome_review,hypothesis_reasoning,knowledge_retrieval):
    perception=build_local_agent_perception(runtime_packet={
      "instrument":symbol,"as_of":as_of,"context":context,"thesis":thesis,
      "scenarios":scenarios,"global_market_context":global_context,"cross_domain_relationships":cross_domain,
      "multiscale_analysis_memory":learning_context,"decision_feedback_summary":outcome_review,
      "methodology_coverage":{"status":"NOT_ASSESSED_OFFLINE","hypothesis_reasoning":hypothesis_reasoning},
      "options_evidence":{"status":"NOT_CONFIGURED","limitations":["No options-chain snapshot was supplied to this offline cycle."]},
    },knowledge_evidence=knowledge_retrieval.get("chunks",[]),source_digest={
      "retrieval_status":knowledge_retrieval.get("status"),"retrieval_method":knowledge_retrieval.get("method"),
      "excluded":knowledge_retrieval.get("excluded",{})})
    compact=build_compact_reasoner_context(perception)
    return compact,prepare_local_agent_request(compact)

def run_offline_intelligence_cycle(*,symbol:str,timeframes:tuple[str,...]=("M15","H1","H4","D1"),
 as_of:str|None=None,horizons:list[dict]|None=None,hypotheses:list[dict]|None=None,
 invoke_local_model:bool=False,local_model:str|None=None,knowledge_index_dir:str|None=None,knowledge_query_terms:tuple[str,...]=())->dict:
    base=run_offline_parquet_review(symbol=symbol,timeframes=timeframes,as_of=as_of)
    data=settings.data_dir
    thesis=json.loads(Path(base["thesis_snapshot"]).read_text(encoding="utf-8"))
    context=json.loads(Path(base["context_snapshot"]).read_text(encoding="utf-8"))
    scenarios=json.loads(Path(base["scenario_snapshot"]).read_text(encoding="utf-8"))
    outlook=build_market_outlook(thesis,horizons or DEFAULT_HORIZONS,as_of=base["as_of"])
    safe_symbol=_safe_symbol(symbol); outlook_path=_persist(data/"offline_outlook"/safe_symbol,outlook["outlook_hash"],outlook)
    graph=context.get("evidence_graph"); definitions=hypotheses if hypotheses is not None else DEFAULT_HYPOTHESES
    if isinstance(graph,dict) and isinstance(graph.get("nodes"),list):
        reasoning=compare_hypotheses(graph,definitions,as_of=base["as_of"])
    else: reasoning={"status":"NOT_AVAILABLE","reason":"Persisted context lacks a usable evidence_graph","hypothesis_definitions":definitions}
    artifacts=[
      {"artifact_id":"context","role":"context","path":base["context_snapshot"],"schema_version":context.get("schema_version"),"observed_at":base["as_of"]},
      {"artifact_id":"scenarios","role":"scenario","path":base["scenario_snapshot"],"parent_artifact_ids":["context"],"schema_version":scenarios.get("schema_version"),"observed_at":base["as_of"]},
      {"artifact_id":"thesis","role":"other","path":base["thesis_snapshot"],"parent_artifact_ids":["context","scenarios"],"schema_version":thesis.get("schema_version"),"observed_at":base["as_of"]},
      {"artifact_id":"outlook","role":"other","path":str(outlook_path),"parent_artifact_ids":["thesis"],"schema_version":outlook.get("schema_version"),"observed_at":base["as_of"]}]
    if base.get("review_path") and Path(base["review_path"]).is_file():
        artifacts.append({"artifact_id":"review","role":"review","path":base["review_path"],"parent_artifact_ids":["context","scenarios"],"schema_version":"review-report","observed_at":base["as_of"]})
    lineage=build_lineage_manifest(instrument=symbol,as_of=base["as_of"],artifacts=artifacts)
    checks=verify_lineage_manifest(lineage,verify_files=True)
    lineage_path=_persist(data/"offline_lineage"/safe_symbol,lineage["manifest_hash"],lineage)
    outcome_review=review_persisted_forecast_outcomes(symbol=symbol,dimensions=("timeframe","model_version"))
    global_context=build_global_market_context(data/"global_context",as_of=base["as_of"])
    global_context_path=_persist(data/"global_context_reports"/safe_symbol,global_context["context_hash"],global_context)
    cross_domain=build_cross_domain_relations(global_context,as_of=base["as_of"])
    cross_domain_path=_persist(data/"cross_domain_reports"/safe_symbol,cross_domain["hash"],cross_domain)
    timeframe_status={tf:{"status":"AVAILABLE",**inventory} for tf,inventory in base.get("parquet_inventory",{}).items()}
    horizon_coverage=build_horizon_coverage(instrument=symbol,as_of=base["as_of"],timeframe_status=timeframe_status)
    learning_context=build_learning_context(data/"forecast_ledger",instrument=symbol,as_of=base["as_of"])
    knowledge_retrieval=retrieve_pdf_chunks(knowledge_index_dir,query_terms=knowledge_query_terms,limit=12) if knowledge_index_dir else {"status":"INDEX_NOT_CONFIGURED","chunks":[]}
    reasoner_context,reasoner_request=_prepare_offline_reasoner_inputs(symbol=symbol,as_of=base["as_of"],
      context=context,thesis=thesis,scenarios=scenarios,global_context=global_context,
      cross_domain=cross_domain,learning_context=learning_context,outcome_review=outcome_review,
      hypothesis_reasoning=reasoning,knowledge_retrieval=knowledge_retrieval)
    local_reasoner_result=None
    if invoke_local_model:
        local_reasoner_result=invoke_local_model(reasoner_context,model=local_model) if local_model else {"status":"MODEL_NOT_CONFIGURED","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    lineage_ok=_lineage_integrity_passed(checks)
    cycle_gates=evaluate_offline_cycle_gates(context=context,review=base,scenarios=scenarios,lineage_checks=checks,as_of=base["as_of"])
    packet_status="COMPOSED_REQUIRES_RUNTIME_VALIDATION" if lineage_ok else "BLOCKED_LINEAGE_INTEGRITY"
    return {"schema_version":"offline-intelligence-cycle/0.1.5","instrument":symbol,"as_of":base["as_of"],"source_mode":"LOCAL_PARQUET_OFFLINE",
      "review":base,"context":context,"scenarios":scenarios,"thesis":thesis,"outlook":outlook,"hypothesis_reasoning":reasoning,
      "persisted_outcome_review":outcome_review,"learning_context":learning_context,"methodology_knowledge_retrieval":knowledge_retrieval,"local_reasoner_result":local_reasoner_result,
      "global_market_context":global_context,"global_market_context_path":str(global_context_path),"cross_domain_relationships":cross_domain,
      "cross_domain_relationships_path":str(cross_domain_path),"horizon_coverage":horizon_coverage,"local_reasoner_request":reasoner_request,
      "outlook_path":str(outlook_path),"lineage_manifest":lineage,"lineage_path":str(lineage_path),"lineage_verification":checks,
      "lineage_integrity_passed":lineage_ok,"cycle_gates":cycle_gates,"status":packet_status,"live_trading_enabled":False,"execution_authorized":False,
      "limitations":["Thesis is heuristic and non-probabilistic.","Outlook cards do not claim calibrated odds or price targets.",
       "Hypothesis reasoning is predicate evidence bookkeeping, not calibrated inference.","Inputs remain local OHLC/derived snapshots; global domains require populated archives and source integrations.",
       "Learning context is cutoff-safe and descriptive; methodology review and strategy changes remain manual/controlled.",
       "PDF retrieval is transparent lexical filtering over extracted unreviewed chunks; citations must be checked against source pages.",
       "Local reasoner invocation is opt-in, loopback-only, bounded and validated against the shared review-only contract."]}
