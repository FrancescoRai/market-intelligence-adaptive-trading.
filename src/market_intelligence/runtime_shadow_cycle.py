"""Local shadow-cycle orchestration. Review-only and fail-closed."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math
from pathlib import Path
import pandas as pd
from .integrated_market_context_pipeline import build_integrated_market_context
from .conditional_scenario_candidates import build_conditional_scenario_candidates
from .market_thesis_synthesis import synthesize_market_thesis
from .market_evidence_engine import evaluate_market_evidence
from .scenario_prioritization_engine import prioritize_scenarios
from .shadow_decision_engine import assess_market_decision
from .scenario_lifecycle_engine import evaluate_scenario_bundle_lifecycle
from .scenario_ranking_engine import rank_conditional_scenarios
from .opportunity_engine import assess_opportunities
from .opportunity_decision_bridge import reconcile_opportunity_decision
from .opportunity_history_store import record_opportunity_observations, project_opportunity_history
from .conditional_forecast_engine import build_conditional_forecasts
from .scenario_forecast_linkage import link_scenarios_to_forecasts
from .shadow_abstention_guard import apply_shadow_abstention_guard
from .scenario_outcome_attribution import attribute_scenario_outcomes
from .scenario_attribution_cohorts import summarize_scenario_attribution
from .scenario_selection_audit import audit_scenario_selection
from .scenario_regime_cohorts import summarize_regime_cohorts
from .data_quality_veto import evaluate_data_quality_veto
from .context_review_bridge import review_context_scenario_bundle
from .settings import settings
from .mt5_adapter import _safe_symbol
from .runtime_decision_memory_bridge import persist_shadow_assessment
from .forecast_evaluation_engine import build_evaluation_report
from .runtime_candidate_risk_review import run_candidate_risk_review
from .decision_analytics_engine import build_decision_analytics
from .local_agent_perception import build_local_agent_perception,build_compact_reasoner_context
from .knowledge_retrieval_local import retrieve_local_knowledge
from .market_vision_engine import build_market_vision
from .runtime_forecast_outcome_rollup import evaluate_saved_shadow_forecasts
from .context_freshness_gate import evaluate_context_freshness
from .evidence_ledger_synthesis import synthesize_evidence_ledger
from .event_risk_window_engine import evaluate_event_risk
from .event_reaction_study import study_event_windows
from .methodology_evidence_coverage import assess_methodology_evidence
from .portfolio_risk_guard import evaluate_portfolio_risk
from .portfolio_stress_simulation import stress_portfolio
from .runtime_input_preflight import inspect_runtime_bars, inspect_bar_timestamps
from .decision_outcome_attribution import attribute_shadow_decisions
from .decision_feedback_summary import summarize_decision_feedback
from .multiscale_analysis_memory import build_multiscale_analysis_memory
from .daily_behavior_study import study_daily_behavior
from .decision_error_taxonomy import classify_batch
from .decision_methodology_attribution import attribute_decision_methodologies
from .global_market_context import build_global_market_context
from .cross_domain_relationships import build_cross_domain_relations
from .macro_evidence_graph import build_macro_evidence_graph
from .decision_research_runtime import build_decision_research_telemetry
from .paper_journal_integrity import audit_paper_journal
from .paper_state_snapshot import build_paper_state_snapshot
from .paper_state_reconciliation import reconcile_paper_state
from .paper_portfolio_summary import summarize_paper_portfolio


def _persist(root, payload, key):
    root.mkdir(parents=True, exist_ok=True)
    path=root/(key+".json")
    encoded=json.dumps(payload,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
    if path.exists() and path.read_text(encoding="utf-8")!=encoded:
        raise FileExistsError("immutable artifact collision")
    if not path.exists():
        tmp=path.with_suffix(".tmp"); tmp.write_text(encoded,encoding="utf-8"); tmp.replace(path)
    return str(path)





def _reject_runtime_json_constant(value):
    raise ValueError("non-finite JSON constant is not accepted: "+str(value))


def _reject_runtime_duplicate_keys(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key: "+str(key))
        result[key]=value
    return result


def _persist_configured_forecast_template(*, instrument, cutoff, scenarios, decision, lifecycle_by_scenario, templates, quality_status, freshness_status, event_status):
    """Persist only an explicitly frozen, measurable scenario forecast."""
    if templates is None:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"NOT_CONFIGURED","records":[],"rejected":[],"execution_authorized":False}
    if not isinstance(templates,list):
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"reason":"TEMPLATES_NOT_ARRAY"}],"execution_authorized":False}
    if decision.get("classification")!="TRADE_CANDIDATE":
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"NOT_APPLICABLE","records":[],"rejected":[],"execution_authorized":False}
    if quality_status!="PASS" or freshness_status!="PASS" or event_status not in {"PASS","NOT_APPLICABLE"}:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"reason":"UPSTREAM_DATA_GATE_NOT_PASS","quality_status":quality_status,"freshness_status":freshness_status,"event_status":event_status}],"execution_authorized":False}
    selected=decision.get("selected_scenario_id")
    selected_row=next((x for x in scenarios.get("candidates",[]) if isinstance(x,dict) and x.get("scenario_id")==selected),None)
    if not selected or not isinstance(selected_row,dict):
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"reason":"SELECTED_SCENARIO_NOT_FOUND"}],"execution_authorized":False}
    lifecycle=lifecycle_by_scenario.get(str(selected),{})
    lifecycle_status=lifecycle.get("status","UNKNOWN") if isinstance(lifecycle,dict) else "UNKNOWN"
    if isinstance(lifecycle,dict) and isinstance(lifecycle.get("outcome"),dict):
        lifecycle_status=lifecycle["outcome"].get("status","UNKNOWN")
    if lifecycle_status in {"INVALIDATED","EXPIRED","ERROR","UNKNOWN","None"}:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"SCENARIO_LIFECYCLE_NOT_ELIGIBLE","lifecycle_status":lifecycle_status}],"execution_authorized":False}

    matches=[x for x in templates if isinstance(x,dict) and x.get("scenario_id")==selected]
    if len(matches)!=1:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"INCOMPLETE","records":[],"rejected":[{"scenario_id":selected,"reason":"EXACTLY_ONE_EXPLICIT_TEMPLATE_REQUIRED","matching_templates":len(matches)}],"execution_authorized":False}
    template=matches[0]
    required=("schema_version","scenario_id","timeframe","model_version","hypothesis","statement","trigger","invalidation","horizon_start_at","horizon_end_at","evaluation")
    missing=[key for key in required if key not in template or template.get(key) is None or template.get(key)==""]
    if missing:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"INCOMPLETE","records":[],"rejected":[{"scenario_id":selected,"reason":"TEMPLATE_FIELDS_MISSING","fields":missing}],"execution_authorized":False}
    if template.get("schema_version")!="forecast-template/0.1.0":
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"UNSUPPORTED_TEMPLATE_SCHEMA"}],"execution_authorized":False}
    timeframe=str(selected_row.get("timeframe","")).upper()
    if template.get("trigger")!=selected_row.get("trigger") or template.get("invalidation")!=selected_row.get("invalidation"):
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"TEMPLATE_TRIGGER_INVALIDATION_MISMATCH"}],"execution_authorized":False}
    if not isinstance(template.get("hypothesis"),str) or not template["hypothesis"].strip() or not isinstance(template.get("statement"),str) or not template["statement"].strip():
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"INCOMPLETE","records":[],"rejected":[{"scenario_id":selected,"reason":"HYPOTHESIS_OR_STATEMENT_INVALID"}],"execution_authorized":False}
    if str(template.get("timeframe","")).upper()!=timeframe:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"TEMPLATE_TIMEFRAME_MISMATCH","scenario_timeframe":timeframe,"template_timeframe":template.get("timeframe")}],"execution_authorized":False}

    cutoff_time=datetime.fromisoformat(str(cutoff).replace("Z","+00:00"))
    if cutoff_time.tzinfo is None or cutoff_time.utcoffset() is None:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"INVALID_INFORMATION_CUTOFF"}],"execution_authorized":False}
    cutoff_time=cutoff_time.astimezone(timezone.utc)
    evidence_nodes=[];seen=set()
    for evidence_row in selected_row.get("evidence",[]) if isinstance(selected_row.get("evidence"),list) else []:
        if not isinstance(evidence_row,dict):
            continue
        try:
            available=datetime.fromisoformat(str(evidence_row.get("available_at","")).replace("Z","+00:00"))
            if available.tzinfo is None or available.utcoffset() is None:
                continue
            available=available.astimezone(timezone.utc)
            if available>cutoff_time:
                continue
            canonical=json.dumps(evidence_row,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
        except (TypeError,ValueError):
            continue
        evidence_id="CTX-"+timeframe+"-"+hashlib.sha256((instrument+"|"+canonical).encode("utf-8")).hexdigest()[:24]
        if evidence_id in seen:
            continue
        seen.add(evidence_id)
        evidence_nodes.append({"node_id":evidence_id,"available_at":available.isoformat(),"epistemic_class":"CONTEXT_FEATURE_REFERENCE"})
    if not evidence_nodes:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"INCOMPLETE","records":[],"rejected":[{"scenario_id":selected,"reason":"NO_CUTOFF_VALID_SCENARIO_EVIDENCE"}],"execution_authorized":False}

    scenario_record={
        "scenario_id":selected,"hypothesis":template["hypothesis"],"statement":template["statement"],
        "trigger":template["trigger"],"invalidation":template["invalidation"],
    }
    try:
        from .forecast_record_builder import draft_forecast_record
        from .forecast_ledger import record_forecast,load_forecast
        record=draft_forecast_record(
            instrument=instrument,timeframe=timeframe,model_version=template["model_version"],
            scenario=scenario_record,information_cutoff=cutoff,issued_at=cutoff,
            horizon_start_at=template["horizon_start_at"],horizon_end_at=template["horizon_end_at"],
            evaluation=template["evaluation"],
            evidence_graph={"instrument":instrument,"timeframe":timeframe,"as_of":cutoff,"nodes":evidence_nodes},
            methodology_versions=template.get("methodology_versions"),
            assumptions=template.get("assumptions"),
        )
        ledger_root=settings.data_dir/"forecast_ledger"
        record_path=record_forecast(ledger_root,record)
        saved=load_forecast(ledger_root,record["forecast_id"])
        return {
            "schema_version":"runtime-forecast-ledger-bridge/0.1.0",
            "status":"PERSISTED_AND_READ_BACK",
            "records":[{"forecast_id":saved["forecast_id"],"scenario_id":selected,"timeframe":timeframe,
                       "record_type":saved["record_type"],"issued_at":saved["issued_at"],
                       "information_cutoff":saved["information_cutoff"],"horizon_end_at":saved["horizon_end_at"],
                       "path":str(record_path),"available_at":saved["issued_at"],"probability":"NOT_ASSIGNED"}],
            "rejected":[],"execution_authorized":False,
        }
    except (OSError,ValueError,TypeError,KeyError) as exc:
        return {"schema_version":"runtime-forecast-ledger-bridge/0.1.0","status":"BLOCKED","records":[],"rejected":[{"scenario_id":selected,"reason":"FORECAST_LEDGER_WRITE_OR_VALIDATION_FAILED","error":f"{type(exc).__name__}: {exc}"}],"execution_authorized":False}


def _compact_macro_actual_observations(graph, *, limit=12):
    """Keep exact, cutoff-validated macro actuals visible when the large graph is compressed."""
    if not isinstance(graph,dict) or not isinstance(graph.get("nodes"),list):
        return []
    rows=[]
    for node in graph["nodes"]:
        if not isinstance(node,dict) or node.get("node_type")!="MACRO_ACTUAL_OBSERVATION":
            continue
        payload=node.get("payload")
        if not isinstance(payload,dict):
            continue
        rows.append({
            "evidence_id":node.get("source_identity"),
            "node_id":node.get("node_id"),
            "event_id":payload.get("event_id"),
            "metric_id":payload.get("metric_id"),
            "measure_definition":payload.get("measure_definition"),
            "value":payload.get("value"),
            "unit":payload.get("unit"),
            "reference_period":payload.get("reference_period"),
            "release_stage":payload.get("release_stage"),
            "seasonal_adjustment":payload.get("seasonal_adjustment"),
            "rate_basis":payload.get("rate_basis"),
            "available_at":node.get("available_at"),
            "release_verification_id":payload.get("release_verification_id"),
            "source_evidence_sha256":payload.get("source_evidence_sha256"),
            "source_reference":payload.get("source_reference"),
        })
    rows.sort(key=lambda row:(row.get("available_at") or "",row.get("evidence_id") or ""),reverse=True)
    return rows[:limit]


def _load_optional_macro_evidence_graph(*, as_of):
    """Load only a macro artifact whose own cutoff does not exceed this cycle."""
    path=settings.data_dir/"macro"/"macro_context.json"
    if not path.is_file():
        return {"status":"NOT_AVAILABLE","reason":"MACRO_CONTEXT_NOT_FOUND","path":str(path)},None
    try:
        macro=json.loads(path.read_text(encoding="utf-8"),parse_constant=_reject_runtime_json_constant,object_pairs_hook=_reject_runtime_duplicate_keys)
        if not isinstance(macro,dict):
            raise ValueError("macro context root must be an object")
        macro_as_of=datetime.fromisoformat(str(macro.get("as_of","")).replace("Z","+00:00"))
        cutoff=datetime.fromisoformat(str(as_of).replace("Z","+00:00"))
        if macro_as_of.tzinfo is None or macro_as_of.utcoffset() is None or cutoff.tzinfo is None or cutoff.utcoffset() is None:
            raise ValueError("macro context and runtime cutoff must be timezone-aware")
        macro_as_of=macro_as_of.astimezone(timezone.utc)
        cutoff=cutoff.astimezone(timezone.utc)
        if macro_as_of>cutoff:
            return {"status":"NOT_AVAILABLE","reason":"MACRO_CONTEXT_CUTOFF_AFTER_RUNTIME_CUTOFF","path":str(path),"macro_as_of":macro_as_of.isoformat(),"runtime_as_of":cutoff.isoformat()},None
        upcoming_release_events=[]
        for section in ("release_calendar", "bea_release_calendar"):
            section_value=macro.get(section)
            candidates=section_value.get("upcoming_events",[]) if isinstance(section_value,dict) else []
            if not isinstance(candidates,list):
                continue
            for event in candidates:
                if not isinstance(event,dict) or not isinstance(event.get("scheduled_at"),str):
                    continue
                scheduled=datetime.fromisoformat(event["scheduled_at"].replace("Z","+00:00"))
                available=datetime.fromisoformat(str(event.get("available_at",event.get("retrieved_at",""))).replace("Z","+00:00"))
                if (scheduled.tzinfo is None or scheduled.utcoffset() is None
                        or available.tzinfo is None or available.utcoffset() is None):
                    continue
                if scheduled.astimezone(timezone.utc)<cutoff or available.astimezone(timezone.utc)>cutoff:
                    continue
                upcoming_release_events.append({key:event.get(key) for key in (
                    "event_id","event_title","provider","scheduled_at","scheduled_timezone",
                    "available_at","source_id","event_status") if key in event})
        upcoming_release_events.sort(key=lambda event:(event["scheduled_at"],event.get("event_id","")))
        graph=build_macro_evidence_graph(macro)
        summary={
            "status":"AVAILABLE" if macro.get("status")=="AVAILABLE" and graph.get("node_count",0)>0 else "INSUFFICIENT_DATA",
            "path":str(path),"as_of":macro_as_of.isoformat(),
            "age_seconds":(cutoff-macro_as_of).total_seconds(),
            "source_observation_count":macro.get("source_observation_count"),
            "feature_count":macro.get("feature_count"),
            "node_count":graph.get("node_count",0),"edge_count":graph.get("edge_count",0),
            "source_coverage":graph.get("source_coverage",{}),
            "actual_observations":_compact_macro_actual_observations(graph),
            "upcoming_release_events":upcoming_release_events[:12],
            "scope":graph.get("scope"),"limitations":["Macro context remains a separate US_MACRO_DAILY evidence graph, not an intraday directional vote.","Source availability is point-in-time validated; source-specific freshness policy is not inferred here."],
        }
        return summary,graph
    except (OSError,ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:
        return {"status":"BLOCKED","reason":"MACRO_CONTEXT_INVALID","error":f"{type(exc).__name__}: {exc}","path":str(path)},None


def _load_optional_global_context(*, as_of):
    """Compose normalized local cross-market snapshots without inferring missing feeds."""
    root=settings.data_dir/"global_context"
    try:
        context=build_global_market_context(root,as_of=as_of)
        relations=build_cross_domain_relations(context,as_of=as_of)
        return context,relations
    except (OSError,ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:
        failure={"schema_version":"global-market-context/0.2.0","as_of":as_of,"status":"BLOCKED","domains":{},"coverage":{"configured_domains":11,"available_domains":0,"observation_count":0,"missing_domains":[],"issues":[{"error":f"{type(exc).__name__}: {exc}"}]}}
        relations={"schema_version":"cross-domain-observation/0.1.0","as_of":as_of,"status":"BLOCKED","observations":[],"excluded_or_incomplete":[{"reason":"GLOBAL_CONTEXT_INVALID","error":f"{type(exc).__name__}: {exc}"}]}
        return failure,relations


def _filter_decision_memory_as_of(decisions, *, as_of):
    """Expose only immutable decisions available by the requested historical cutoff."""
    cutoff_dt=datetime.fromisoformat(str(as_of).replace("Z","+00:00"))
    if cutoff_dt.tzinfo is None or cutoff_dt.utcoffset() is None:
        raise ValueError("decision-memory cutoff must be timezone-aware")
    cutoff_dt=cutoff_dt.astimezone(timezone.utc)
    visible=[]
    for decision in decisions if isinstance(decisions,list) else []:
        if not isinstance(decision,dict):
            raise ValueError("decision memory contains a non-object record")
        try:
            decision_at=datetime.fromisoformat(str(decision.get("decision_at","")).replace("Z","+00:00"))
            if decision_at.tzinfo is None or decision_at.utcoffset() is None:
                raise ValueError("timezone missing")
            decision_at=decision_at.astimezone(timezone.utc)
        except (TypeError,ValueError):
            raise ValueError("decision memory contains an invalid decision timestamp") from None
        if decision_at<=cutoff_dt:
            visible.append(decision)
    return visible

def _build_historical_decision_feedback(decisions, outcome_attribution, *, as_of):
    """Join retrospective observations to immutable decisions by exact decision ID."""
    cutoff_dt=datetime.fromisoformat(str(as_of).replace("Z","+00:00"))
    if cutoff_dt.tzinfo is None or cutoff_dt.utcoffset() is None:
        raise ValueError("feedback cutoff must be timezone-aware")
    cutoff_dt=cutoff_dt.astimezone(timezone.utc)

    rows_by_decision={}
    for outcome in outcome_attribution.get("records",[]) if isinstance(outcome_attribution,dict) else []:
        if isinstance(outcome,dict) and outcome.get("decision_id"):
            rows_by_decision.setdefault(str(outcome["decision_id"]),[]).append(outcome)
    skipped_by_decision={}
    for item in outcome_attribution.get("skipped",[]) if isinstance(outcome_attribution,dict) else []:
        if isinstance(item,dict) and item.get("decision_id"):
            skipped_by_decision.setdefault(str(item["decision_id"]),[]).append(item.get("reason","OUTCOME_NOT_EVALUABLE"))

    feedback_rows=[]
    for decision in decisions if isinstance(decisions,list) else []:
        if not isinstance(decision,dict):
            continue
        decision_id=str(decision.get("decision_id",""))
        try:
            decision_at=datetime.fromisoformat(str(decision.get("decision_at","")).replace("Z","+00:00"))
            if decision_at.tzinfo is None or decision_at.utcoffset() is None:
                continue
            decision_at=decision_at.astimezone(timezone.utc)
        except (TypeError,ValueError):
            continue
        if decision_at>cutoff_dt:
            continue
        outcomes=rows_by_decision.get(decision_id,[])
        mature=sum(1 for item in outcomes if item.get("status")=="MATURE")
        immature=sum(1 for item in outcomes if item.get("status")=="IMMATURE")
        if mature and immature:
            status="PARTIALLY_MATURE"
        elif mature:
            status="OUTCOMES_MATURE"
        elif immature:
            status="OUTCOMES_PENDING"
        elif skipped_by_decision.get(decision_id):
            status="NOT_EVALUABLE"
        else:
            status="NO_OUTCOME_RECORDS"
        feedback_rows.append({
            "decision_id":decision_id,
            "decision_at":decision_at.isoformat(),
            "market_classification":decision.get("decision_source_classification") or decision.get("decision_type"),
            "decision_disposition":decision.get("decision_type"),
            "direction":decision.get("direction"),
            "timeframe":decision.get("timeframe"),
            "regime":decision.get("regime"),
            "risk_assessment_status":decision.get("risk_assessment",{}).get("status") if isinstance(decision.get("risk_assessment"),dict) else "UNKNOWN",
            "scenario_refs":decision.get("scenario_refs",[]),
            "mature_observation_count":mature,
            "immature_observation_count":immature,
            "outcomes":outcomes,
            "reason_codes":sorted(set(str(x) for x in skipped_by_decision.get(decision_id,[]) if x)),
            "status":status,
        })
    mature_count=sum(1 for row in feedback_rows if row["mature_observation_count"])
    pending_count=sum(1 for row in feedback_rows if row["status"] in {"OUTCOMES_PENDING","PARTIALLY_MATURE"})
    not_evaluable_count=sum(1 for row in feedback_rows if row["status"] in {"NOT_EVALUABLE","NO_OUTCOME_RECORDS"})
    return {
        "schema_version":"runtime-decision-feedback/0.2.0",
        "as_of":cutoff_dt.isoformat(),
        "decision_count":len(feedback_rows),
        "decisions_with_mature_outcomes":mature_count,
        "decisions_with_pending_outcomes":pending_count,
        "decisions_not_evaluable":not_evaluable_count,
        "records":feedback_rows,
        "match_policy":"EXACT_DECISION_ID_TO_FORWARD_BAR_ATTRIBUTION",
        "interpretation":"DESCRIPTIVE_MARKET_DIRECTION_ONLY",
        "learning_enabled":False,
        "execution_authorized":False,
        "order_submission_allowed":False,
        "live_trading_enabled":False,
        "limitations":[
            "Feedback is linked to immutable decisions by decision_id, not regenerated scenario IDs.",
            "Directional price observations do not imply fills, PnL or profitability.",
            "Risk-deferred market candidates remain separately identifiable as DEFER.",
            "No automated model adaptation or parameter update occurs.",
        ],
    }

def _validate_runtime_snapshot_timestamp(value, *, as_of, label, max_age_seconds=None):
    """Validate a supplied snapshot against the decision cutoff and an explicit source policy."""
    if not isinstance(value,str) or not value.strip():
        return {"status":"NOT_RUN","reason":label+"_TIMESTAMP_NOT_SUPPLIED","observed_at":None}
    if isinstance(max_age_seconds,bool) or not isinstance(max_age_seconds,(int,float)) or not math.isfinite(float(max_age_seconds)) or max_age_seconds<=0:
        return {"status":"NOT_RUN","reason":label+"_MAX_AGE_POLICY_NOT_CONFIGURED","observed_at":None}
    try:
        observed=datetime.fromisoformat(value.replace("Z","+00:00"))
        cutoff=datetime.fromisoformat(str(as_of).replace("Z","+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None or cutoff.tzinfo is None or cutoff.utcoffset() is None:
            raise ValueError("timezone required")
        observed=observed.astimezone(timezone.utc)
        cutoff=cutoff.astimezone(timezone.utc)
    except (TypeError,ValueError):
        return {"status":"BLOCKED","reason":label+"_TIMESTAMP_INVALID","observed_at":None}
    if observed>cutoff:
        return {"status":"BLOCKED","reason":label+"_SNAPSHOT_AFTER_CUTOFF","observed_at":observed.isoformat()}
    age_seconds=(cutoff-observed).total_seconds()
    if age_seconds>float(max_age_seconds):
        return {"status":"BLOCKED","reason":label+"_SNAPSHOT_STALE","observed_at":observed.isoformat(),"age_seconds":age_seconds,"max_age_seconds":float(max_age_seconds)}
    return {"status":"PASS","reason":None,"observed_at":observed.isoformat(),"information_cutoff":cutoff.isoformat(),"age_seconds":age_seconds,"max_age_seconds":float(max_age_seconds)}


def _aggregate_cycle_gates(*, veto, freshness, event_risk, decision, risk_review, portfolio_guard, portfolio_stress, evidence_ledger, methodology_coverage=None, scenarios=None, scenario_lifecycle=None, forecasts=None, decision_memory=None, scenario_forecast_linkage=None, forecast_ledger=None, global_market_context=None, cross_domain_context=None, macro_context_status=None):
    veto=veto if isinstance(veto,dict) else {"status":"BLOCKED","blockers":["QUALITY_INPUT_NOT_OBJECT"]}
    freshness=freshness if isinstance(freshness,dict) else {"status":"BLOCKED","blockers":["FRESHNESS_INPUT_NOT_OBJECT"]}
    event_risk=event_risk if isinstance(event_risk,dict) else {"status":"BLOCKED","blockers":["EVENT_RISK_INPUT_NOT_OBJECT"]}
    decision=decision if isinstance(decision,dict) else {"classification":"INVALID"}
    risk_review=risk_review if isinstance(risk_review,dict) else {"status":"BLOCKED","reason_codes":["RISK_REVIEW_INPUT_NOT_OBJECT"]}
    portfolio_guard=portfolio_guard if isinstance(portfolio_guard,dict) else {"status":"BLOCKED","blockers":["PORTFOLIO_INPUT_NOT_OBJECT"]}
    portfolio_stress=portfolio_stress if isinstance(portfolio_stress,dict) else {"status":"BLOCKED","blockers":["PORTFOLIO_STRESS_INPUT_NOT_OBJECT"]}
    evidence_ledger=evidence_ledger if isinstance(evidence_ledger,dict) else {"status":"BLOCKED","reason_codes":["EVIDENCE_LEDGER_INPUT_NOT_OBJECT"]}
    if methodology_coverage is not None and not isinstance(methodology_coverage,dict):
        methodology_coverage={"summary":{"conflicted":1},"input_error":"METHODOLOGY_COVERAGE_NOT_OBJECT"}
    if forecasts is not None and not isinstance(forecasts,dict):
        forecasts={"forecast_count":None,"input_error":"FORECAST_OUTPUT_NOT_OBJECT"}
    if decision_memory is not None and not isinstance(decision_memory,dict):
        decision_memory={"status":"NOT_RECORDED","input_error":"DECISION_MEMORY_NOT_OBJECT"}
    if scenario_forecast_linkage is not None and not isinstance(scenario_forecast_linkage,dict):
        scenario_forecast_linkage=None
    gates=[]; blockers=[]; incomplete=[]
    def add(name,status,required=True,detail=None):
        gates.append({"gate":name,"status":status,"required":required,"detail":detail})
        if not required:
            return
        if status=="BLOCKED": blockers.append(name)
        elif status not in {"PASS","PASS_WITH_WARNINGS","PASS_FOR_SHADOW_REVIEW","NOT_APPLICABLE"}: incomplete.append(name)

    abstention=decision.get("abstention_guard",{}) if isinstance(decision.get("abstention_guard"),dict) else {}
    classification=decision.get("market_classification") or abstention.get("original_classification") or decision.get("classification")
    candidate_requested=classification=="TRADE_CANDIDATE"
    valid_classifications={"TRADE_CANDIDATE","NO_TRADE","WATCH","BLOCKED","REVIEW","DEFER"}
    add("DECISION","BLOCKED" if classification=="BLOCKED" or classification not in valid_classifications else "PASS",detail=classification if classification in valid_classifications else "INVALID_CLASSIFICATION")
    add("SHADOW_ABSTENTION","BLOCKED" if candidate_requested and abstention.get("abstained") else "PASS" if candidate_requested else "NOT_APPLICABLE",detail={"abstained":bool(abstention.get("abstained")),"reason_codes":abstention.get("reason_codes",[])})

    def normalize_candidate_gate(source_status, accepted):
        return source_status if not candidate_requested or source_status in accepted else "BLOCKED"
    quality_status=normalize_candidate_gate(veto.get("status"), {"PASS"})
    freshness_status=normalize_candidate_gate(freshness.get("status"), {"PASS"})
    event_status=normalize_candidate_gate(event_risk.get("status"), {"PASS","NOT_APPLICABLE"})
    add("DATA_QUALITY",quality_status,detail={"source_status":veto.get("status"),"blockers":veto.get("blockers",[]),"candidate_requires_explicit_pass":candidate_requested})
    add("CONTEXT_FRESHNESS",freshness_status,detail={"source_status":freshness.get("status"),"blockers":freshness.get("blockers",[]),"candidate_requires_explicit_pass":candidate_requested})
    add("EVENT_RISK",event_status,detail={"source_status":event_risk.get("status"),"blockers":event_risk.get("blockers",event_risk.get("reason",[])),"candidate_requires_explicit_pass":candidate_requested})

    selected=decision.get("selected_scenario_id") or decision.get("market_selected_scenario_id") or decision.get("original_selected_scenario_id") or abstention.get("original_selected_scenario_id")
    scenario_candidate_rows=scenarios.get("candidates",[]) if isinstance(scenarios,dict) else []
    scenario_rows=scenario_candidate_rows if isinstance(scenario_candidate_rows,list) else []
    lifecycle_rows=scenario_lifecycle if isinstance(scenario_lifecycle,list) else []
    lifecycle_by_id={str(item.get("scenario_id")):item for item in lifecycle_rows if isinstance(item,dict) and item.get("scenario_id")}
    selected_lifecycle=lifecycle_by_id.get(str(selected),{}) if selected else {}
    selected_lifecycle_status=selected_lifecycle.get("status")
    if isinstance(selected_lifecycle.get("outcome"),dict):
        selected_lifecycle_status=selected_lifecycle["outcome"].get("status")
    if candidate_requested:
        lifecycle_gate="PASS" if selected and selected_lifecycle and selected_lifecycle_status not in {None,"ERROR","INVALIDATED","EXPIRED"} else "BLOCKED"
        add("SCENARIO_LIFECYCLE",lifecycle_gate,detail={"selected_scenario_id":selected,"lifecycle_status":selected_lifecycle_status,"fail_closed":True})
    elif scenario_rows:
        evaluated_ids=set(lifecycle_by_id)
        missing_ids=sorted(str(x.get("scenario_id")) for x in scenario_rows if isinstance(x,dict) and x.get("scenario_id") and str(x.get("scenario_id")) not in evaluated_ids)
        lifecycle_gate="PASS" if not missing_ids else "INCOMPLETE"
        add("SCENARIO_LIFECYCLE",lifecycle_gate,detail={"candidate_count":len(scenario_rows),"evaluated_count":len(evaluated_ids),"missing_scenario_ids":missing_ids})
    else:
        add("SCENARIO_LIFECYCLE","NOT_APPLICABLE",detail="no scenario candidates")

    raw_linkage_rows=scenario_forecast_linkage.get("links",[]) if isinstance(scenario_forecast_linkage,dict) else []
    linkage_rows=raw_linkage_rows if isinstance(raw_linkage_rows,list) else []
    selected_link=next((x for x in linkage_rows if isinstance(x,dict) and x.get("scenario_id")==selected),None)
    selected_association_count=selected_link.get("association_count",0) if isinstance(selected_link,dict) else 0
    selected_association_count=selected_association_count if isinstance(selected_association_count,int) and not isinstance(selected_association_count,bool) and selected_association_count>=0 else 0
    if candidate_requested:
        linkage_gate="PASS" if selected_link and selected_association_count>0 and not selected_link.get("scenario_excluded_from_review") else "BLOCKED"
        add("SCENARIO_FORECAST_LINKAGE",linkage_gate,detail={"selected_scenario_id":selected,"association_count":selected_association_count,"status":selected_link.get("status") if selected_link else "MISSING","fail_closed":True})
    elif scenarios is not None and forecasts is not None:
        add("SCENARIO_FORECAST_LINKAGE","PASS" if scenario_forecast_linkage is not None else "INCOMPLETE",detail={"status":scenario_forecast_linkage.get("schema_version") if isinstance(scenario_forecast_linkage,dict) else "MISSING"})

    if candidate_requested:
        risk_status=risk_review.get("status")
        normalized_risk_gate="PASS_FOR_SHADOW_REVIEW" if risk_status=="PASS_FOR_SHADOW_REVIEW" else "BLOCKED"
        add("CANDIDATE_RISK",normalized_risk_gate,detail={"risk_status":risk_status,"reason_codes":risk_review.get("reason_codes",[]),"fail_closed":True})
    else:
        add("CANDIDATE_RISK","NOT_APPLICABLE",detail="decision is not a trade candidate")

    portfolio_status=portfolio_guard.get("status")
    stress_status=portfolio_stress.get("status")
    if candidate_requested:
        portfolio_gate="PASS" if portfolio_status=="PASS" else "BLOCKED"
        stress_gate="PASS" if stress_status=="PASS" else "BLOCKED"
        add("PORTFOLIO_RISK",portfolio_gate,detail={"source_status":portfolio_status,"blockers":portfolio_guard.get("blockers",[]),"missing_policy_limits":portfolio_guard.get("missing_policy_limits",[]),"candidate_requires_complete_snapshot":True})
        add("PORTFOLIO_STRESS",stress_gate,detail={"source_status":stress_status,"blockers":portfolio_stress.get("blockers",[]),"candidate_requires_complete_stress":True})
    else:
        add("PORTFOLIO_RISK",portfolio_status,detail=portfolio_guard.get("blockers",[]))
        add("PORTFOLIO_STRESS",stress_status,detail=portfolio_stress.get("blockers",[]))

    ledger_status=evidence_ledger.get("status")
    ledger_gate="PASS" if ledger_status=="SYNTHESIZED" else "BLOCKED" if ledger_status=="MIXED" else ledger_status
    add("EVIDENCE_LEDGER",ledger_gate,detail=evidence_ledger.get("reason_codes",[]))
    forecast_ledger=forecast_ledger if isinstance(forecast_ledger,dict) else {"status":"NOT_CONFIGURED","records":[]}
    raw_forecast_records=forecast_ledger.get("records",[])
    persisted_forecast_records=raw_forecast_records if isinstance(raw_forecast_records,list) else []
    selected_forecast_record=next((record for record in persisted_forecast_records
        if isinstance(record,dict) and record.get("scenario_id")==selected
        and record.get("record_type")=="FORECAST"
        and isinstance(record.get("forecast_id"),str) and record.get("forecast_id")
        and record.get("timeframe")==next((row.get("timeframe") for row in scenario_rows if isinstance(row,dict) and row.get("scenario_id")==selected),None)
    ),None)
    if forecasts is not None:
        forecast_items=forecasts.get("forecasts",forecasts.get("items",[]))
        forecast_count=forecasts.get("forecast_count",len(forecast_items) if isinstance(forecast_items,list) else None)
        total_forecast_count=(forecast_count if isinstance(forecast_count,int) and not isinstance(forecast_count,bool) else 0)+len(persisted_forecast_records)
        add("FORECAST_OUTPUT","PASS" if total_forecast_count>0 else "INCOMPLETE",detail={"conditional_range_forecast_count":forecast_count,"persisted_forecast_record_count":len(persisted_forecast_records)})
    ledger_persist_status=forecast_ledger.get("status")
    if candidate_requested:
        ledger_gate_status="PASS" if ledger_persist_status=="PERSISTED_AND_READ_BACK" and selected_forecast_record else "BLOCKED"
        add("FORECAST_LEDGER_PERSISTENCE",ledger_gate_status,required=True,detail={"status":ledger_persist_status,"record_count":len(persisted_forecast_records),"selected_scenario_id":selected,"selected_scenario_record_found":selected_forecast_record is not None,"scenario_specific_record_required":True,"rejected":forecast_ledger.get("rejected",[])})
    else:
        ledger_gate_status="PASS" if ledger_persist_status=="PERSISTED_AND_READ_BACK" and persisted_forecast_records else "NOT_APPLICABLE" if ledger_persist_status in {"NOT_CONFIGURED","NOT_APPLICABLE"} else "INCOMPLETE"
        add("FORECAST_LEDGER_PERSISTENCE",ledger_gate_status,required=False,detail={"status":ledger_persist_status,"record_count":len(persisted_forecast_records),"rejected":forecast_ledger.get("rejected",[])})
    if decision_memory is not None:
        memory_status=decision_memory.get("status")
        memory_gate_status="PASS" if memory_status in {"RECORDED_AND_READ_BACK","RECORDED"} else "BLOCKED" if memory_status=="IMMUTABLE_RECORD_CONFLICT" else "INCOMPLETE"
        add("DECISION_MEMORY",memory_gate_status,detail={"status":memory_status,"risk_status":decision_memory.get("risk_status")})
    if methodology_coverage is not None:
        mc=methodology_coverage.get("summary",{})
        mc_status="BLOCKED" if mc.get("conflicted",0)>0 else "PASS"
        add("METHODOLOGY_CONFLICTS",mc_status,detail=mc)

    macro_context_status=macro_context_status if isinstance(macro_context_status,dict) else {"status":"NOT_AVAILABLE","reason":"NOT_SUPPLIED"}
    global_market_context=global_market_context if isinstance(global_market_context,dict) else {"status":"NOT_AVAILABLE","coverage":{}}
    cross_domain_context=cross_domain_context if isinstance(cross_domain_context,dict) else {"status":"NOT_AVAILABLE","observations":[]}
    global_coverage=global_market_context.get("coverage",{}) if isinstance(global_market_context.get("coverage"),dict) else {}
    macro_gate_status="PASS" if macro_context_status.get("status")=="AVAILABLE" else "BLOCKED" if macro_context_status.get("status")=="BLOCKED" else "NOT_APPLICABLE"
    global_gate_status="PASS" if global_market_context.get("status")=="AVAILABLE" else "BLOCKED" if global_market_context.get("status")=="BLOCKED" else "NOT_APPLICABLE"
    cross_gate_status="PASS" if cross_domain_context.get("status")=="AVAILABLE" else "BLOCKED" if cross_domain_context.get("status")=="BLOCKED" else "NOT_APPLICABLE"
    add("MACRO_CONTEXT",macro_gate_status,required=False,detail=macro_context_status)
    add("GLOBAL_MARKET_CONTEXT",global_gate_status,required=False,detail={"status":global_market_context.get("status"),"coverage":global_coverage})
    add("CROSS_DOMAIN_RELATIONSHIPS",cross_gate_status,required=False,detail={"status":cross_domain_context.get("status"),"relationship_count":len(cross_domain_context.get("observations",[])) if isinstance(cross_domain_context.get("observations"),list) else None})
    advisory={"scenario_candidates":len(scenario_rows),"scenario_lifecycle_evaluated":len(lifecycle_rows),"scenario_lifecycle_states":{},"forecast_count":forecasts.get("forecast_count") if isinstance(forecasts,dict) else None,"forecast_ledger_status":forecast_ledger.get("status"),"forecast_ledger_records":len(persisted_forecast_records),"decision_memory_status":decision_memory.get("status") if isinstance(decision_memory,dict) else None,"global_market_context":{"status":global_market_context.get("status"),"available_domains":global_coverage.get("available_domains"),"observation_count":global_coverage.get("observation_count"),"stale_observation_count":global_coverage.get("stale_observation_count"),"freshness_unassessed_count":global_coverage.get("freshness_unassessed_count"),"issues":len(global_coverage.get("issues",[])) if isinstance(global_coverage.get("issues"),list) else None},"cross_domain_relationship_count":len(cross_domain_context.get("observations",[])) if isinstance(cross_domain_context.get("observations"),list) else None,"macro_context":{"status":macro_context_status.get("status"),"node_count":macro_context_status.get("node_count"),"age_seconds":macro_context_status.get("age_seconds")},"coverage_notes":[]}
    for item in lifecycle_rows:
        if not isinstance(item,dict):
            state="INVALID_RECORD"
        else:
            state=str(item.get("status","UNKNOWN"))
            if isinstance(item.get("outcome"),dict):
                state=str(item["outcome"].get("status","UNKNOWN"))
        advisory["scenario_lifecycle_states"][state]=advisory["scenario_lifecycle_states"].get(state,0)+1
    if advisory["scenario_candidates"]==0: advisory["coverage_notes"].append("NO_SCENARIO_CANDIDATES")
    if advisory["forecast_count"]==0: advisory["coverage_notes"].append("NO_CONDITIONAL_FORECASTS")
    if not lifecycle_rows and scenario_rows: advisory["coverage_notes"].append("NO_LIFECYCLE_EVALUATIONS")

    if candidate_requested and incomplete:
        blockers.extend("CANDIDATE_GATE_INCOMPLETE:"+name for name in incomplete)
        incomplete=[]
    blockers=sorted(set(blockers))
    status="BLOCKED" if blockers else "REVIEW_ONLY_READY" if not incomplete else "REVIEW_ONLY_INCOMPLETE"
    return {"schema_version":"runtime-cycle-gate-summary/0.6.0","status":status,"gates":gates,"blockers":blockers,"incomplete":incomplete,"advisory_coverage":advisory,"candidate_admission":"BLOCKED" if candidate_requested and blockers else "REVIEW_ONLY" if candidate_requested else "NOT_APPLICABLE","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
def run_runtime_shadow_cycle(*, symbol, timeframes=("M15","H1","H4","D1"), as_of=None, market_data_root=None, event_calendar=None, event_price_rows=None, methodology_evidence=None, indicator_evidence_records=None, forecast_templates=None, portfolio_positions=None, portfolio_equity=None, portfolio_limits=None, portfolio_observed_at=None, portfolio_max_age_seconds=None, portfolio_stress_exposures=None, portfolio_stress_scenarios=None, portfolio_stress_observed_at=None, portfolio_stress_max_age_seconds=None, candidate_risk_inputs=None, paper_orders_db=None, paper_execution_journal_db=None, paper_valuation_input=None, invoke_local_model=False, local_model=None, local_reasoner_endpoint="http://127.0.0.1:11434/api/generate", local_reasoner_timeout_seconds=180):
    cutoff=as_of or datetime.now(timezone.utc).isoformat()
    try:
        parsed_cutoff=datetime.fromisoformat(str(cutoff).replace("Z","+00:00"))
        if parsed_cutoff.tzinfo is None or parsed_cutoff.utcoffset() is None:
            raise ValueError("timezone required")
        cutoff=parsed_cutoff.astimezone(timezone.utc).isoformat()
    except (TypeError,ValueError):
        raise ValueError("as_of must be a timezone-aware ISO timestamp") from None
    if not isinstance(symbol,str) or not symbol.strip():
        raise ValueError("symbol must be a nonempty string")
    symbol=symbol.strip()
    if not isinstance(timeframes,(tuple,list)) or not timeframes or any(not isinstance(tf,str) or not tf.strip() for tf in timeframes):
        raise ValueError("timeframes must be a nonempty tuple/list of nonempty strings")
    timeframes=tuple(tf.strip().upper() for tf in timeframes)
    if len(set(timeframes))!=len(timeframes):
        raise ValueError("duplicate timeframes are not allowed after normalization")
    from .runtime_indicator_evidence import build_runtime_indicator_evidence
    indicator_evidence=build_runtime_indicator_evidence(indicator_evidence_records,symbol=symbol,timeframes=timeframes,as_of=cutoff)
    base=Path(market_data_root) if market_data_root else settings.market_data_dir/"ohlc"/_safe_symbol(symbol)
    imported_dataset_integrity={"status":"NOT_APPLICABLE","reason":"STANDARD_MARKET_ARCHIVE"}
    if market_data_root:
        # Accept both the importer-returned <dataset>/ohlc root and the
        # symbol-specific root used by lower-level callers.
        if not any((base/tf).is_dir() for tf in timeframes) and any((base/symbol/tf).is_dir() for tf in timeframes):
            base=base/symbol
        dataset_root=base.parent.parent
        if ("market_imports" in {part.casefold() for part in base.parts}
                or (dataset_root/"raw.csv").exists()
                or (dataset_root/"manifest.json").exists()):
            from .external_ohlc_csv import verify_external_import_dataset
            verified=[]
            for tf in timeframes:
                try:
                    verified.append(verify_external_import_dataset(dataset_root,symbol=symbol,timeframe=tf))
                except ValueError as exc:
                    raise ValueError(f"imported market data integrity check failed for {symbol}/{tf}: {exc}") from exc
            imported_dataset_integrity={
                "status":"VERIFIED",
                "datasets":verified,
                "execution_authorized":False,
                "order_submission_allowed":False,
                "live_trading_enabled":False,
            }
    frames={}
    for tf in timeframes:
        paths=sorted((base/tf).glob("date=*/bars.parquet"))
        if not paths: raise FileNotFoundError(f"missing Parquet partitions for {symbol}/{tf}")
        frame=pd.concat([pd.read_parquet(p) for p in paths],ignore_index=True)
        if "time" not in frame.columns:
            raise ValueError(f"{symbol}/{tf} is missing the time column")
        timestamp_issues=inspect_bar_timestamps(frame["time"].tolist())
        if timestamp_issues:
            raise ValueError(f"{symbol}/{tf} has invalid or timezone-naive timestamps: {timestamp_issues[:10]}")
        frame["time"]=pd.to_datetime(frame["time"],utc=True,errors="coerce")
        frame=frame.loc[frame["time"].notna() & (frame["time"]<=pd.Timestamp(cutoff))].reset_index(drop=True)
        if frame.empty: raise ValueError(f"no bars at cutoff for {tf}")
        frames[tf]=frame
    preflight=inspect_runtime_bars(frames,as_of=cutoff,required_timeframes=timeframes)
    if preflight["status"]=="BLOCKED": raise ValueError("runtime preflight blocked: "+json.dumps(preflight,sort_keys=True))
    context=build_integrated_market_context(frames,instrument=symbol,source="LOCAL_PARQUET",as_of=cutoff)
    vision=build_market_vision(context,as_of=cutoff)
    veto=evaluate_data_quality_veto(context,required_timeframes=tuple(timeframes))
    freshness=evaluate_context_freshness(context,as_of=cutoff,max_age_seconds={"M1":720,"M5":1800,"M15":14400,"M30":28800,"H1":43200,"H4":129600,"D1":432000,"W1":1209600,"MN1":5184000})
    if freshness["status"]=="BLOCKED":
        veto["blockers"]=sorted(set(veto.get("blockers",[])+["FRESHNESS:"+x for x in freshness["blockers"]]))
        veto["status"]="BLOCKED"
    event_risk=evaluate_event_risk(event_calendar,as_of=cutoff,instrument=symbol) if event_calendar is not None else {"status":"NOT_RUN","reason":"event calendar not supplied","blockers":[],"execution_authorized":False}
    if event_risk["status"]=="BLOCKED":
        veto["blockers"]=sorted(set(veto.get("blockers",[])+event_risk["blockers"]))
        veto["status"]="BLOCKED"
    scenarios=build_conditional_scenario_candidates(context,as_of=cutoff)
    thesis=synthesize_market_thesis(context,scenarios,as_of=cutoff)
    evidence=evaluate_market_evidence(context,thesis,scenarios,as_of=cutoff)
    forecasts=build_conditional_forecasts(context,evidence,scenarios,as_of=cutoff)
    ledger_records=[]
    for tf_row in evidence.get("timeframes",[]):
        if tf_row.get("status")!="AVAILABLE":continue
        value=float(tf_row.get("score",0))
        bias="BULLISH" if value>0.08 else "BEARISH" if value< -0.08 else "NEUTRAL"
        strength="STRONG" if abs(value)>=0.5 else "MODERATE" if abs(value)>=0.2 else "WEAK"
        ledger_records.append({"evidence_id":"TF-"+str(tf_row.get("timeframe"))+"-"+str(tf_row.get("available_at")),"bias":bias,"strength":strength,"available_at":tf_row.get("available_at"),"source_group":"TIMEFRAME-"+str(tf_row.get("timeframe")),"source_type":"DETERMINISTIC_TECHNICAL","methodology":"MULTI_TIMEFRAME_CONTEXT","description":"Aggregated causal timeframe evidence"})
    evidence_ledger=synthesize_evidence_ledger(ledger_records,as_of=cutoff,minimum_required_sources=3)
    event_rows_for_reaction=event_calendar.get("events",[]) if isinstance(event_calendar,dict) else event_calendar or []
    event_reaction=study_event_windows(event_rows_for_reaction,event_price_rows or [],as_of=cutoff) if event_price_rows is not None else {"status":"NOT_RUN","reason":"event price rows not supplied","execution_authorized":False}
    scenario_priority=prioritize_scenarios(scenarios,evidence,thesis,as_of=cutoff)

    bars_by_tf={tf:[{**row,"time":row["time"].isoformat() if hasattr(row.get("time"),"isoformat") else str(row.get("time"))} for row in frame.to_dict("records")] for tf,frame in frames.items()}
    lifecycle_bundle=evaluate_scenario_bundle_lifecycle(scenarios,bars_by_tf,as_of=cutoff)
    lifecycle=[item["outcome"] if "outcome" in item else {"scenario_id":item.get("scenario_id"),"status":"ERROR","error_type":item.get("error_type")} for item in lifecycle_bundle.get("results",[])]
    lifecycle_by_scenario={str(x.get("scenario_id")):x for x in lifecycle if isinstance(x,dict)}
    scenario_ranking=rank_conditional_scenarios(scenarios,as_of=cutoff,evidence_by_timeframe={str(x.get("timeframe")):{"score":x.get("score"),"available_at":x.get("available_at")} for x in evidence.get("timeframes",[]) if isinstance(x,dict)},lifecycle_by_scenario=lifecycle_by_scenario)
    opportunity_assessment=assess_opportunities(instrument=symbol,scenarios=scenarios,as_of=cutoff,evidence=evidence,forecasts=forecasts,thesis=thesis,lifecycle_by_scenario=lifecycle_by_scenario)
    decision=assess_market_decision(context=context,evidence=evidence,scenarios=scenarios,prioritization=scenario_priority,quality_veto=veto,as_of=cutoff,lifecycle_by_scenario=lifecycle_by_scenario)
    market_decision=dict(decision)
    decision=apply_shadow_abstention_guard(decision,evidence=evidence,quality_veto=veto,freshness=freshness,event_risk=event_risk,scenario_ranking=scenario_ranking,lifecycle_by_scenario=lifecycle_by_scenario)
    opportunity_decision_bridge=reconcile_opportunity_decision(opportunity_assessment=opportunity_assessment,decision=decision,as_of=cutoff)
    opportunity_history=record_opportunity_observations(settings.data_dir/"opportunity_history"/_safe_symbol(symbol),opportunity_assessment,as_of=cutoff)
    opportunity_history_projection=project_opportunity_history(settings.data_dir/"opportunity_history"/_safe_symbol(symbol),as_of=cutoff)
    scenario_selection_audit=audit_scenario_selection(scenarios,scenario_ranking,decision,lifecycle_by_scenario,as_of=cutoff)
    knowledge_terms=[symbol,str(vision.get("dominant_regime_label","")), "market structure liquidity volatility trend range accumulation distribution"]
    knowledge_terms.extend(str(x.get("scenario_id",x.get("title",x.get("description","")))) for x in scenarios.get("candidates",[])[:8])
    knowledge_query=" ".join(knowledge_terms)
    knowledge_result=retrieve_local_knowledge(knowledge_query,root=settings.data_dir/"knowledge",limit=20,as_of=cutoff)
    local_methodology_evidence=[]
    for item in knowledge_result.get("items",[]):
        if not isinstance(item,dict) or not isinstance(item.get("evidence_id"),str):
            continue
        document_id=item.get("document_id")
        if not isinstance(document_id,str) or not document_id.strip():
            continue
        local_methodology_evidence.append({
            "evidence_id":item["evidence_id"],
            "methodology":item.get("methodology") or "METHODOLOGY_UNSPECIFIED",
            "type":item.get("type") or item.get("kind") or "DOCUMENT_REFERENCE",
            "source":item.get("source") or document_id,
            "source_group":item.get("source_group") or "LOCAL_KNOWLEDGE:"+document_id,
            "source_type":item.get("source_type") or item.get("format") or "LOCAL_DOCUMENT",
            "bias":item.get("bias") or "UNKNOWN",
            "strength":item.get("strength") or "UNKNOWN",
            "available_at":item["available_at"],
            "document_id":document_id,
            "page_start":item.get("page_start"),
            "page_end":item.get("page_end"),
            "source_quote_hash":item.get("source_quote_hash"),
            "description":item.get("title") or item.get("description") or "",
        })
    supplied_methodology_evidence=[item for item in methodology_evidence if isinstance(item,dict)] if isinstance(methodology_evidence,list) else []
    combined_methodology_evidence=supplied_methodology_evidence+local_methodology_evidence
    methodology_coverage=assess_methodology_evidence(combined_methodology_evidence,as_of=cutoff)
    forecast_ledger_bridge=_persist_configured_forecast_template(instrument=symbol,cutoff=cutoff,scenarios=scenarios,decision=decision,lifecycle_by_scenario=lifecycle_by_scenario,templates=forecast_templates,quality_status=veto.get("status"),freshness_status=freshness.get("status"),event_status=event_risk.get("status"))
    forecast_ledger_link_records=[{**item,"issued_at":item.get("issued_at"),"available_at":item.get("available_at"),"directional_bias":"UNKNOWN","horizon":"FROZEN_MEASURABLE_OUTCOME_RULE"} for item in forecast_ledger_bridge.get("records",[]) if isinstance(item,dict)]
    linkage_forecasts={**forecasts,"forecasts":list(forecasts.get("forecasts",[]))+forecast_ledger_link_records,"forecast_count":forecasts.get("forecast_count",0)+len(forecast_ledger_link_records)}
    scenario_forecast_linkage=link_scenarios_to_forecasts(scenarios,linkage_forecasts,lifecycle_by_scenario,as_of=cutoff)
    scenario_outcome_attribution=attribute_scenario_outcomes(scenarios,bars_by_tf,as_of=cutoff)
    scenario_attribution_cohorts=summarize_scenario_attribution(scenario_outcome_attribution)
    regime_label=vision.get("dominant_regime_label",vision.get("regime_label"))
    scenario_regime_cohorts=summarize_regime_cohorts(scenario_outcome_attribution,regime_by_timeframe={tf:regime_label for tf in timeframes})
    memory_root=settings.data_dir/"decision_memory"/_safe_symbol(symbol)
    forecast_outcomes=evaluate_saved_shadow_forecasts(root=settings.data_dir/"runtime_shadow_cycle"/_safe_symbol(symbol),bars_by_timeframe=bars_by_tf,as_of=cutoff,instrument=symbol)
    forecast_evaluation=build_evaluation_report(settings.data_dir,as_of=cutoff,instrument=symbol)
    portfolio_snapshot_validation=_validate_runtime_snapshot_timestamp(portfolio_observed_at,as_of=cutoff,label="PORTFOLIO",max_age_seconds=portfolio_max_age_seconds)
    if portfolio_equity is not None and portfolio_positions is not None and portfolio_snapshot_validation["status"]=="PASS":
        portfolio_guard=evaluate_portfolio_risk(positions=portfolio_positions,account_equity=portfolio_equity,as_of=cutoff,limits=portfolio_limits or {})
        portfolio_guard["snapshot_validation"]=portfolio_snapshot_validation
        portfolio_guard["information_cutoff"]=cutoff
    else:
        portfolio_guard={"status":"BLOCKED" if portfolio_snapshot_validation["status"]=="BLOCKED" else "NOT_RUN","reason":portfolio_snapshot_validation.get("reason") or "portfolio equity or explicit positions snapshot not supplied","snapshot_validation":portfolio_snapshot_validation,"execution_authorized":False}
    portfolio_stress_validation=_validate_runtime_snapshot_timestamp(portfolio_stress_observed_at,as_of=cutoff,label="PORTFOLIO_STRESS",max_age_seconds=portfolio_stress_max_age_seconds)
    if portfolio_stress_exposures is not None and portfolio_stress_scenarios is not None and portfolio_stress_validation["status"]=="PASS":
        portfolio_stress=stress_portfolio(portfolio_stress_exposures,portfolio_stress_scenarios,as_of=cutoff)
        portfolio_stress["snapshot_validation"]=portfolio_stress_validation
        portfolio_stress["information_cutoff"]=cutoff
    else:
        portfolio_stress={"status":"BLOCKED" if portfolio_stress_validation["status"]=="BLOCKED" else "NOT_RUN","reason":portfolio_stress_validation.get("reason") or "stress inputs not supplied","snapshot_validation":portfolio_stress_validation,"execution_authorized":False}
    risk_review=run_candidate_risk_review(decision=decision,inputs=candidate_risk_inputs)
    market_classification=market_decision.get("classification")
    gate_decision=dict(market_decision)
    gate_decision["abstention_guard"]=decision.get("abstention_guard",{})
    admission_preview=_aggregate_cycle_gates(veto=veto,freshness=freshness,event_risk=event_risk,decision=gate_decision,risk_review=risk_review,portfolio_guard=portfolio_guard,portfolio_stress=portfolio_stress,evidence_ledger=evidence_ledger,methodology_coverage=methodology_coverage,scenarios=scenarios,scenario_lifecycle=lifecycle,forecasts=forecasts,scenario_forecast_linkage=scenario_forecast_linkage,forecast_ledger=forecast_ledger_bridge)
    selected_market_scenario=decision.get("selected_scenario_id") or decision.get("original_selected_scenario_id") or market_decision.get("selected_scenario_id")
    admission_blocked=market_classification=="TRADE_CANDIDATE" and admission_preview.get("status")!="REVIEW_ONLY_READY"
    final_decision=dict(decision)
    final_decision.update({"market_classification":market_classification,"market_direction":market_decision.get("direction") or decision.get("original_direction"),"market_selected_scenario_id":selected_market_scenario,"market_decision_hash":market_decision.get("decision_hash"),"admission_assessment":{"status":admission_preview.get("status"),"blockers":admission_preview.get("blockers",[]),"incomplete":admission_preview.get("incomplete",[]),"candidate_admission":"BLOCKED" if admission_blocked else admission_preview.get("candidate_admission","NOT_APPLICABLE")}})
    if admission_blocked:
        final_decision.update({"classification":"DEFER","direction":None,"selected_scenario_id":None,"selected_scenario_priority":None,"risk_review_required":False,"risk_review_status":"NOT_REQUIRED_ADMISSION_BLOCKED","rationale":"Market candidate deferred because one or more required runtime admission gates did not pass."})
        final_decision["admission_assessment"]["reason_codes"]=sorted(set(admission_preview.get("blockers",[])+["CANDIDATE_ADMISSION_BLOCKED"]))
        final_decision["decision_hash"]=hashlib.sha256(json.dumps({k:v for k,v in final_decision.items() if k!="decision_hash"},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    decision=final_decision
    candidate_risk_passed=(market_classification!="TRADE_CANDIDATE" or (risk_review.get("status")=="PASS_FOR_SHADOW_REVIEW" and not admission_blocked))
    risk_constrained_disposition={
        "schema_version":"risk-constrained-shadow-disposition/0.2.0",
        "market_classification":market_classification,
        "shadow_classification":decision.get("classification"),
        "risk_status":risk_review.get("status"),
        "candidate_admission":admission_preview.get("candidate_admission","NOT_APPLICABLE"),
        "status":"BLOCKED" if market_classification=="TRADE_CANDIDATE" and not candidate_risk_passed else "PASS_FOR_SHADOW_REVIEW" if market_classification=="TRADE_CANDIDATE" else "NOT_APPLICABLE",
        "reason_codes":sorted(set(risk_review.get("reason_codes",[])+admission_preview.get("blockers",[])+admission_preview.get("incomplete",[]))),
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    memory_result=persist_shadow_assessment(memory_root,decision,scenario_bundle=scenarios,context=context,evidence=evidence,forecasts=forecasts,risk_review=risk_review,methodology_evidence=combined_methodology_evidence,persisted_forecast_records=forecast_ledger_bridge.get("records",[]),forecast_root=settings.data_dir/"forecast_ledger")
    decision_analytics=build_decision_analytics(memory_root,as_of=cutoff,instrument=symbol,forecast_root=settings.data_dir/"forecast_ledger")
    # Read-only historical decision memory context; never feeds execution or modifies past records.
    from .decision_memory import list_decisions
    historical_decisions=_filter_decision_memory_as_of(list_decisions(memory_root, instrument=symbol,forecast_root=settings.data_dir/"forecast_ledger"),as_of=cutoff)
    memory_history_summary={"schema_version":"shadow-memory-history/0.1.0","instrument":symbol,"as_of":cutoff,"decision_count":len(historical_decisions),"types":{},"latest_decisions":[]}
    for historical in historical_decisions:
        kind=str(historical.get("decision_type","UNKNOWN")); memory_history_summary["types"][kind]=memory_history_summary["types"].get(kind,0)+1
    historical_decisions.sort(key=lambda x:(x.get("decision_at",""),x.get("decision_id","")),reverse=True)
    methodology_evidence_rows=[]
    for historical in historical_decisions:
        for reference in historical.get("evidence_refs",[]) if isinstance(historical.get("evidence_refs",[]),list) else []:
            if isinstance(reference,dict):
                methodology_evidence_rows.append({**reference,"decision_id":historical.get("decision_id")})
    memory_history_summary["latest_decisions"]=[{"decision_id":x.get("decision_id"),"decision_at":x.get("decision_at"),"decision_type":x.get("decision_type"),"rationale":x.get("rationale"),"scenario_refs":x.get("scenario_refs",[])} for x in historical_decisions[:10]]
    memory_history_summary["read_only"]=True; memory_history_summary["learning_enabled"]=False; memory_history_summary["execution_authorized"]=False
    decision_outcome_attribution=attribute_shadow_decisions(historical_decisions,bars_by_tf,as_of=cutoff,horizons=(1,3,5))
    decision_outcome_rows=decision_outcome_attribution.get("records",[])
    multiscale_analysis_memory=build_multiscale_analysis_memory(
        decisions=historical_decisions,outcomes=decision_outcome_rows,
        instrument=symbol,as_of=cutoff)
    daily_behavior_study=study_daily_behavior(bars_by_tf.get("D1",[]),as_of=cutoff)
    from .news_rss_ingestion import load_news_evidence
    news_evidence=load_news_evidence(settings.data_dir/"news_feeds",as_of=cutoff,instrument=symbol)
    from .options_chain_snapshot import load_options_evidence
    options_evidence=load_options_evidence(settings.data_dir/"options",instrument=symbol,as_of=cutoff)
    from .cftc_cot import load_cftc_cot_evidence
    cftc_positioning=load_cftc_cot_evidence(settings.data_dir/"positioning"/"cftc",
        instrument=symbol,as_of=cutoff)
    decision_methodology_attribution=attribute_decision_methodologies(historical_decisions,methodology_evidence_rows,as_of=cutoff,decision_outcomes=decision_outcome_rows)
    decision_feedback_summary=summarize_decision_feedback(decision_outcome_rows,as_of=cutoff)
    mature_decision_rows=[row for row in decision_outcome_rows if isinstance(row,dict) and row.get("status")=="MATURE"]
    decision_error_taxonomy=classify_batch(mature_decision_rows,as_of=cutoff)
    mature_decision_ids=sorted({str(row.get("decision_id")) for row in mature_decision_rows if row.get("decision_id")})
    immature_decision_rows=[row for row in decision_outcome_rows if isinstance(row,dict) and row.get("status")=="IMMATURE"]
    descriptive_feedback={
        "schema_version":"historical-outcome-feedback/0.2.0",
        "status":"OUTCOMES_AVAILABLE" if mature_decision_rows else "OUTCOMES_PENDING" if immature_decision_rows else "NO_EVALUABLE_DECISION_RECORDS",
        "as_of":cutoff,
        "decision_count":len(historical_decisions),
        "evaluated_decision_count":len({str(row.get("decision_id")) for row in decision_outcome_rows if row.get("decision_id")}),
        "mature_decision_count":len(mature_decision_ids),
        "mature_observation_count":len(mature_decision_rows),
        "immature_observation_count":len(immature_decision_rows),
        "skipped_decision_count":len(decision_outcome_attribution.get("skipped",[])),
        "learning_enabled":False,
        "interpretation":"DESCRIPTIVE_MARKET_DIRECTION_ONLY",
        "limitations":decision_outcome_attribution.get("limitations",[]),
        "execution_authorized":False,
        "order_submission_allowed":False,
        "live_trading_enabled":False,
    }
    decision_feedback=_build_historical_decision_feedback(historical_decisions,decision_outcome_attribution,as_of=cutoff)
    # A413: canonical immutable ledger feedback assembled for this instrument/cutoff.
    from .decision_ledger_feedback_bridge import build_ledger_feedback_packet
    decision_ledger_feedback=build_ledger_feedback_packet(
        decisions=historical_decisions,instrument=symbol,as_of=cutoff,
        ledger_root=settings.data_dir/"forecast_ledger",
    )
    from .decision_feedback_coverage import summarize_feedback_coverage
    decision_feedback_coverage=summarize_feedback_coverage(decision_ledger_feedback)
    review=review_context_scenario_bundle(context,scenarios,as_of=cutoff)
    macro_context_status,macro_evidence_graph=_load_optional_macro_evidence_graph(as_of=cutoff)
    global_market_context,cross_domain_relationships=_load_optional_global_context(as_of=cutoff)
    gate_summary=_aggregate_cycle_gates(veto=veto,freshness=freshness,event_risk=event_risk,decision=gate_decision,risk_review=risk_review,portfolio_guard=portfolio_guard,portfolio_stress=portfolio_stress,evidence_ledger=evidence_ledger,methodology_coverage=methodology_coverage,scenarios=scenarios,scenario_lifecycle=lifecycle,forecasts=forecasts,decision_memory=memory_result,scenario_forecast_linkage=scenario_forecast_linkage,forecast_ledger=forecast_ledger_bridge,global_market_context=global_market_context,cross_domain_context=cross_domain_relationships,macro_context_status=macro_context_status)
    # A persistence conflict or incomplete memory write must also suppress the
    # final packet candidate, even though the immutable prior record is untouched.
    post_persist_admission_blocked=market_classification=="TRADE_CANDIDATE" and gate_summary.get("status")!="REVIEW_ONLY_READY"
    if post_persist_admission_blocked:
        decision=dict(decision)
        decision.update({"classification":"DEFER","direction":None,"selected_scenario_id":None,"selected_scenario_priority":None,"risk_review_required":False,"risk_review_status":"NOT_REQUIRED_ADMISSION_BLOCKED","persistence_consistency":"BLOCKED"})
        decision_admission=dict(decision.get("admission_assessment",{}))
        decision_admission.update({"status":"BLOCKED","candidate_admission":"BLOCKED","final_gate_blockers":gate_summary.get("blockers",[]),"reason_codes":sorted(set(decision_admission.get("reason_codes",[])+gate_summary.get("blockers",[])+["FINAL_ADMISSION_NOT_CLOSED"]))})
        decision["admission_assessment"]=decision_admission
        decision["decision_hash"]=hashlib.sha256(json.dumps({k:v for k,v in decision.items() if k!="decision_hash"},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        risk_constrained_disposition=dict(risk_constrained_disposition)
        risk_constrained_disposition.update({"shadow_classification":"DEFER","status":"BLOCKED","candidate_admission":"BLOCKED","reason_codes":sorted(set(risk_constrained_disposition.get("reason_codes",[])+gate_summary.get("blockers",[])+["FINAL_ADMISSION_NOT_CLOSED"]))})
    research_telemetry=build_decision_research_telemetry(
        instrument=symbol,cutoff=cutoff,memory_root=memory_root,
        historical_decisions=historical_decisions,outcome_rows=decision_outcome_rows,
        methodology_attribution=decision_methodology_attribution,error_taxonomy=decision_error_taxonomy,
        current_decision_id=memory_result.get("decision_id") or market_decision.get("decision_id"),
        market_decision=market_decision,scenarios=scenarios,scenario_ranking=scenario_ranking,
        lifecycle_by_scenario=lifecycle_by_scenario,evidence=evidence,context=context,veto=veto,
        freshness=freshness,event_risk=event_risk,global_market_context=global_market_context,
        macro_context_status=macro_context_status,gate_summary=gate_summary,forecast_root=settings.data_dir/"forecast_ledger",
    )
    from .paper_execution_performance import load_runtime_paper_performance
    paper_execution_performance=load_runtime_paper_performance(orders_db=paper_orders_db,journal_db=paper_execution_journal_db,as_of=cutoff)
    paper_monetary_valuation=None
    if paper_valuation_input is not None:
        try:
            from .paper_execution_performance import value_paper_performance
            paper_monetary_valuation=value_paper_performance(paper_execution_performance,valuation_input=paper_valuation_input)
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            paper_monetary_valuation={"status":"BLOCKED","reason_codes":["PAPER_VALUATION_RECONSTRUCTION_FAILED"],"error_type":type(exc).__name__,"execution_authorized":False}
    from .paper_decision_feedback import build_paper_decision_feedback
    paper_decision_feedback=build_paper_decision_feedback(decisions=historical_decisions,
        paper_performance=paper_execution_performance,as_of=cutoff,paper_valuation=paper_monetary_valuation)
    from .local_review_history import load_prior_local_reviews
    prior_local_review_history=load_prior_local_reviews(settings.data_dir/"runtime_shadow_cycle"/_safe_symbol(symbol),instrument=symbol,as_of=cutoff)
    from .local_review_outcomes import attribute_local_review_scenarios
    local_review_scenario_outcomes=attribute_local_review_scenarios(prior_local_review_history.get("reviews",[]),bars_by_tf.get("H1",[]),as_of=cutoff)
    perception=build_local_agent_perception(runtime_packet={"instrument":symbol,"as_of":cutoff,"context":context,"market_vision":vision,"thesis":thesis,"market_evidence":evidence,"evidence_ledger":evidence_ledger,"scenarios":scenarios,"scenario_prioritization":scenario_priority,"scenario_ranking":scenario_ranking,"opportunity_assessment":opportunity_assessment,"opportunity_history":opportunity_history,"opportunity_history_projection":opportunity_history_projection,"opportunity_decision_bridge":opportunity_decision_bridge,"scenario_lifecycle":lifecycle,"scenario_lifecycle_bundle":lifecycle_bundle,"conditional_forecasts":forecasts,"paper_monetary_valuation":paper_monetary_valuation,"paper_decision_feedback":paper_decision_feedback,"forecast_ledger":forecast_ledger_bridge,"scenario_forecast_linkage":scenario_forecast_linkage,"scenario_outcome_attribution":scenario_outcome_attribution,"scenario_attribution_cohorts":scenario_attribution_cohorts,"scenario_regime_cohorts":scenario_regime_cohorts,"scenario_selection_audit":scenario_selection_audit,"forecast_evaluation":forecast_evaluation,"forecast_outcomes":forecast_outcomes,"decision_assessment":decision,"market_decision_assessment":market_decision,"cycle_gate_summary":gate_summary,"risk_constrained_disposition":risk_constrained_disposition,"quality_veto":veto,"context_freshness":freshness,"event_risk":event_risk,"event_reaction_study":event_reaction,"methodology_coverage":methodology_coverage,"portfolio_risk_guard":portfolio_guard,"portfolio_stress":portfolio_stress,"risk_review":risk_review,"decision_memory":memory_result,"paper_execution_performance":paper_execution_performance,"paper_monetary_valuation":paper_monetary_valuation,"paper_decision_feedback":paper_decision_feedback,"global_market_context":global_market_context,"cross_domain_relationships":cross_domain_relationships,"macro_context_status":macro_context_status,"macro_evidence_graph":macro_evidence_graph,"decision_memory_history":memory_history_summary,"decision_outcome_attribution":decision_outcome_attribution,"multiscale_analysis_memory":multiscale_analysis_memory,"prior_local_review_history":prior_local_review_history,"local_review_scenario_outcomes":local_review_scenario_outcomes,"daily_behavior_study":daily_behavior_study,"news_evidence":news_evidence,"options_evidence":options_evidence,"cftc_positioning":cftc_positioning,"decision_feedback_summary":decision_feedback_summary,"decision_error_taxonomy":decision_error_taxonomy,"decision_methodology_attribution":decision_methodology_attribution,"descriptive_feedback":descriptive_feedback,"decision_feedback":decision_feedback,"decision_ledger_feedback":decision_ledger_feedback,"decision_feedback_coverage":decision_feedback_coverage,"research_telemetry":research_telemetry,"review":review},knowledge_evidence=knowledge_result.get("items",[]),source_digest={"retrieval_status":knowledge_result.get("status"),"retrieval_method":knowledge_result.get("method"),"excluded":knowledge_result.get("excluded",{})})
    local_reasoner_request=None
    local_reasoner_result={"status":"NOT_INVOKED","role":"ADVISORY_ONLY","reason":"LOCAL_MODEL_INVOCATION_DISABLED","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    if invoke_local_model:
        try:
            from .local_agent_analysis_pipeline import prepare_local_agent_request
            from .local_model_adapter import invoke_local_model
            reasoner_context=build_compact_reasoner_context(perception)
            local_reasoner_request=prepare_local_agent_request(reasoner_context)
            if not isinstance(local_model,str) or not local_model.strip():
                local_reasoner_result={"status":"MODEL_NOT_CONFIGURED","role":"ADVISORY_ONLY","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
            elif isinstance(local_reasoner_timeout_seconds,bool) or not isinstance(local_reasoner_timeout_seconds,(int,float)) or local_reasoner_timeout_seconds<=0:
                local_reasoner_result={"status":"INVALID_TIMEOUT","role":"ADVISORY_ONLY","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
            else:
                local_reasoner_result=invoke_local_model(
                    reasoner_context,model=local_model,endpoint=local_reasoner_endpoint,
                    timeout_seconds=float(local_reasoner_timeout_seconds)
                )
                local_reasoner_result["role"]="ADVISORY_ONLY"
                local_reasoner_result["execution_authorized"]=False
                local_reasoner_result["order_submission_allowed"]=False
                local_reasoner_result["live_trading_enabled"]=False
        except (ValueError,TypeError,KeyError,OSError) as exc:
            local_reasoner_result={"status":"LOCAL_REASONER_INTEGRATION_FAILED","role":"ADVISORY_ONLY","error_type":type(exc).__name__,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    paper_path=settings.data_dir/"paper_trades.sqlite"
    paper_state_snapshot=build_paper_state_snapshot(paper_path)
    paper_state_reconciliation=reconcile_paper_state(paper_path)
    paper_portfolio_summary=summarize_paper_portfolio(paper_state_snapshot)
    paper_journal_integrity=audit_paper_journal(paper_path) if paper_path.exists() else {"schema_version":"paper-journal-audit/0.1.0","status":"NOT_CONFIGURED","reason":"JOURNAL_NOT_PRESENT","read_only":True,"execution_authorized":False,"trading_authorized":False}
    from .runtime_multi_asset_bridge import build_runtime_return_evidence
    cross_asset_return_evidence=build_runtime_return_evidence(frames=frames,as_of=cutoff)
    packet={"schema_version":"runtime-shadow-cycle/0.5.0","instrument":symbol,"as_of":cutoff,"market_data_integrity":imported_dataset_integrity,"indicator_evidence":indicator_evidence,
        "runtime_input_preflight":preflight,"context":context,"opportunity_assessment":opportunity_assessment,"opportunity_decision_bridge":opportunity_decision_bridge,"context_freshness":freshness,"event_risk":event_risk,"event_reaction_study":event_reaction,"methodology_coverage":methodology_coverage,"portfolio_risk_guard":portfolio_guard,"portfolio_stress":portfolio_stress,"evidence_ledger":evidence_ledger,"market_vision":vision,"scenarios":scenarios,"scenario_prioritization":scenario_priority,"scenario_ranking":scenario_ranking,"scenario_lifecycle":lifecycle,"scenario_lifecycle_bundle":lifecycle_bundle,"decision_assessment":decision,"market_decision_assessment":market_decision,"thesis":thesis,"market_evidence":evidence,
        "conditional_forecasts":forecasts,"forecast_ledger":forecast_ledger_bridge,"scenario_forecast_linkage":scenario_forecast_linkage,"scenario_outcome_attribution":scenario_outcome_attribution,"scenario_regime_cohorts":scenario_regime_cohorts,"scenario_selection_audit":scenario_selection_audit,"forecast_evaluation":forecast_evaluation,"forecast_outcomes":forecast_outcomes,"decision_analytics":decision_analytics,"risk_review":risk_review,"risk_constrained_disposition":risk_constrained_disposition,"decision_memory":memory_result,"global_market_context":global_market_context,"cross_domain_relationships":cross_domain_relationships,"macro_context_status":macro_context_status,"macro_evidence_graph":macro_evidence_graph,"decision_memory_history":memory_history_summary,"decision_outcome_attribution":decision_outcome_attribution,"multiscale_analysis_memory":multiscale_analysis_memory,"prior_local_review_history":prior_local_review_history,"local_review_scenario_outcomes":local_review_scenario_outcomes,"daily_behavior_study":daily_behavior_study,"news_evidence":news_evidence,"options_evidence":options_evidence,"cftc_positioning":cftc_positioning,"decision_feedback_summary":decision_feedback_summary,"decision_error_taxonomy":decision_error_taxonomy,"decision_methodology_attribution":decision_methodology_attribution,"descriptive_feedback":descriptive_feedback,"decision_feedback":decision_feedback,"decision_ledger_feedback":decision_ledger_feedback,"research_telemetry":research_telemetry,"quality_veto":veto,"review":review,"local_agent_perception":perception,"local_reasoner_request":local_reasoner_request,"local_reasoner_result":local_reasoner_result,"knowledge_retrieval":knowledge_result,
        "paper_journal_integrity":paper_journal_integrity,"paper_state_snapshot":paper_state_snapshot,"paper_state_reconciliation":paper_state_reconciliation,"paper_portfolio_summary":paper_portfolio_summary,"paper_execution_performance":paper_execution_performance,"paper_monetary_valuation":paper_monetary_valuation,"paper_decision_feedback":paper_decision_feedback,"cross_asset_return_evidence":cross_asset_return_evidence,"cycle_gate_summary":gate_summary,"status":gate_summary["status"],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
        "limitations":["Forecasts are deterministic ATR-based conditional projections, not probabilities or targets.",
        "Independent candidate risk review requires explicit validated snapshot/policy/proposal inputs; absent inputs fail closed.",
        "No broker calls, orders or execution authorization."]}
    packet["packet_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    root=settings.data_dir/"runtime_shadow_cycle"/_safe_symbol(symbol)
    _persist(root,packet,packet["packet_hash"])
    return packet
