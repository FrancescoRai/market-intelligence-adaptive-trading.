from market_intelligence.local_agent_perception import REASONER_CONTEXT_CHAR_LIMIT,_collect_visible_evidence_ids,build_local_agent_perception,build_compact_reasoner_context,render_local_agent_system_brief

def test_perception_bundle_has_guardrails_and_hash():
 packet={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","context":{"x":1}}
 bundle=build_local_agent_perception(runtime_packet=packet,knowledge_evidence=[{"evidence_id":"E1","text":"rule","verified":True}])
 assert bundle["bundle_hash"] and bundle["execution_authorized"] is False
 assert bundle["knowledge_evidence"][0]["evidence_id"]=="E1"
 assert "never place orders" in render_local_agent_system_brief(bundle).lower()


def test_perception_preserves_integrated_risk_and_historical_feedback():
    multiscale={"periods":{"daily":[{"period_key":"2026-12-01"}]},"learning_enabled":False}
    daily_study={"transitions":{"BEARISH":{"reversal_rate":0.6,"count":20}},"learning_enabled":False}
    packet={
        "instrument":"EURUSD",
        "as_of":"2026-11-27T12:00:00Z",
        "risk_review":{"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"]},
        "risk_constrained_disposition":{"shadow_classification":"DEFER","execution_authorized":False},
        "decision_outcome_attribution":{"record_count":2,"records":[{"status":"MATURE"},{"status":"IMMATURE"}]},
        "decision_feedback_summary":{"group_count":1},
        "decision_error_taxonomy":{"record_count":1},
        "decision_memory_history":{"decision_count":3},
        "descriptive_feedback":{"status":"OUTCOMES_AVAILABLE","learning_enabled":False},
        "multiscale_analysis_memory":multiscale,
        "daily_behavior_study":daily_study,
    }
    bundle=build_local_agent_perception(runtime_packet=packet)
    assert bundle["risk_review"]["status"]=="BLOCKED"
    assert bundle["risk_constrained_disposition"]["shadow_classification"]=="DEFER"
    assert bundle["decision_outcome_attribution"]["record_count"]==2
    assert bundle["decision_feedback_summary"]["group_count"]==1
    assert bundle["decision_error_taxonomy"]["record_count"]==1
    assert bundle["decision_memory_history"]["decision_count"]==3
    assert bundle["descriptive_feedback"]["learning_enabled"] is False
    assert bundle["multiscale_analysis_memory"] == multiscale
    assert bundle["daily_behavior_study"] == daily_study


def test_perception_exposes_cutoff_bound_news_claims():
    news={"status":"AVAILABLE","as_of":"2026-12-02T16:00:00Z","items":[{"title":"Fed update","available_at":"2026-12-02T15:00:00Z"}]}
    bundle=build_local_agent_perception(runtime_packet={"instrument":"XAUUSD","as_of":"2026-12-02T16:00:00Z","news_evidence":news})
    assert bundle["news_evidence"] == news
    assert "unverified publisher claims" in render_local_agent_system_brief(bundle).lower()


def test_perception_exposes_options_with_dealer_side_caveat():
    options={"status":"AVAILABLE","positioning_interpretation":"OPEN_INTEREST_ONLY_DEALER_SIDE_UNKNOWN"}
    bundle=build_local_agent_perception(runtime_packet={"instrument":"NAS100","as_of":"2026-12-03T15:00:00Z","options_evidence":options})
    assert bundle["options_evidence"] == options
    brief=render_local_agent_system_brief(bundle).lower()
    assert "oi is not dealer positioning" in brief and "no observed gex" in brief
    assert bundle["execution_authorized"] is False

def test_perception_exposes_first_seen_cftc_future_positioning():
    cot={"schema_version":"cftc-positioning-evidence/0.1.0","status":"AVAILABLE",
        "instrument":"XAUUSD","report_key":"GOLD","report_type":"DISAGGREGATED_FUTURES_ONLY",
        "contract_market_code":"088691","contract_market_name":"GOLD",
        "proxy_description":"COMEX gold futures related proxy","as_of":"2026-12-18T12:00:00Z",
        "record_count":1,"records":[{"evidence_id":"CFTC:GOLD:2026-12-08:abc123",
            "report_date":"2026-12-08","available_at":"2026-12-18T12:00:00Z",
            "contract_groups":{"managed_money":{"long":10,"short":20}}}],
        "limitations":["report date is not release timestamp"]}
    bundle=build_local_agent_perception(runtime_packet={"instrument":"XAUUSD",
        "as_of":"2026-12-18T12:00:00Z","cftc_positioning":cot})
    assert bundle["cftc_positioning"]==cot
    compact=build_compact_reasoner_context(bundle)
    assert compact["cftc_positioning"]["records"][0]["available_at"]=="2026-12-18T12:00:00Z"
    assert "CFTC:GOLD:2026-12-08:abc123" in compact["evidence_registry"]
    brief=render_local_agent_system_brief(bundle).lower()
    assert "do not infer publication time from report date" in brief


def test_perception_exposes_historical_methodology_attribution():
    packet={
        "instrument":"EURUSD",
        "as_of":"2026-11-27T12:00:00Z",
        "decision_methodology_attribution":{
            "schema_version":"decision-methodology-attribution/0.3.0",
            "decision_count":2,
            "group_count":1,
            "records":[{"decision_id":"d1","methodology":"WYCKOFF","source_family":"PDF-WYCKOFF"}],
            "execution_authorized":False,
        },
    }
    bundle=build_local_agent_perception(runtime_packet=packet)
    assert bundle["decision_methodology_attribution"]["group_count"]==1
    assert bundle["decision_methodology_attribution"]["records"][0]["methodology"]=="WYCKOFF"


def test_agent_bundle_preserves_source_methodology_and_decision_gate_context():
    runtime_packet={"instrument":"EURUSD","as_of":"2026-11-28T10:00:00Z","scenario_ranking":{"ranked_candidates":[]},"scenario_forecast_linkage":{"links":[]},"cycle_gate_summary":{"status":"BLOCKED"},"decision_memory":{"status":"RECORDED_AND_READ_BACK"},"market_decision_assessment":{"classification":"TRADE_CANDIDATE"},"portfolio_stress":{"status":"NOT_RUN"}}
    knowledge=[{"evidence_id":"WY-1","document_id":"doc-1","methodology":"WYCKOFF","source":"research-pdf","source_group":"PDF-WYCKOFF","source_type":"LOCAL_DOCUMENT","bias":"BULLISH","strength":"MODERATE","description":"spring context","extraction_status":"VERIFIED","available_at":"2026-11-28T09:00:00Z"}]
    result=build_local_agent_perception(runtime_packet=runtime_packet,knowledge_evidence=knowledge)
    row=result["knowledge_evidence"][0]
    assert row["source"]=="research-pdf"
    assert row["source_group"]=="PDF-WYCKOFF"
    assert row["bias"]=="BULLISH"
    assert result["scenario_ranking"]==runtime_packet["scenario_ranking"]
    assert result["scenario_forecast_linkage"]==runtime_packet["scenario_forecast_linkage"]
    assert result["cycle_gate_summary"]==runtime_packet["cycle_gate_summary"]
    assert result["decision_memory"]==runtime_packet["decision_memory"]
    assert result["market_decision"]==runtime_packet["market_decision_assessment"]
    assert result["schema_version"]=="local-agent-perception/0.8.0"
    assert result["execution_authorized"] is False


def test_agent_bundle_includes_macro_and_global_context_domains():
    runtime_packet={"instrument":"EURUSD","as_of":"2026-11-28T10:00:00Z","global_market_context":{"status":"AVAILABLE","coverage":{"available_domains":2}},"cross_domain_relationships":{"status":"AVAILABLE","observations":[{"relation_id":"r1"}]},"macro_context_status":{"status":"AVAILABLE","node_count":5},"macro_evidence_graph":{"scope":"US_MACRO_DAILY","nodes":[{"node_id":"n1"}]}}
    result=build_local_agent_perception(runtime_packet=runtime_packet)
    assert result["global_market_context"]==runtime_packet["global_market_context"]
    assert result["cross_domain_relationships"]==runtime_packet["cross_domain_relationships"]
    assert result["macro_context_status"]==runtime_packet["macro_context_status"]
    assert result["macro_evidence_graph"]==runtime_packet["macro_evidence_graph"]
    assert result["schema_version"]=="local-agent-perception/0.8.0"


def test_compact_reasoner_context_receives_upcoming_macro_release_calendar():
    events=[{"event_id":"BEA:2026-12-23:test","event_title":"Personal Income and Outlays",
        "provider":"BEA","scheduled_at":"2026-12-23T13:30:00Z",
        "available_at":"2026-12-18T12:00:00Z","source_id":"SRC-BEA-RELEASE-SCHEDULE-HTML-2026-A"}]
    actuals=[{"evidence_id":"actual_bea_pce","metric_id":"BEA_PCE_PRICE_INDEX_MOM",
        "value":"0.3","unit":"PERCENT","reference_period":"2026-10",
        "release_stage":"INITIAL","available_at":"2026-12-18T12:00:00Z"}]
    bundle=build_local_agent_perception(runtime_packet={"instrument":"XAUUSD",
        "as_of":"2026-12-18T12:05:00Z","macro_context_status":{
            "status":"AVAILABLE","upcoming_release_events":events,
            "actual_observations":actuals,"source_coverage":{"macro_observations":{
                "eligible_rows":4696,"included_nodes":4696,"series_counts":{"large":"x"*5000}}},
            "limitations":["large limitation"*100]},
        "macro_evidence_graph":{"schema_version":"macro-evidence-graph/0.1.0",
            "scope":"US_MACRO_DAILY","status":"AVAILABLE","as_of":"2026-12-18T12:00:00Z",
            "node_count":50,"edge_count":50,"nodes":[{"node_id":str(i),"text":"x"*1200} for i in range(50)],
            "edges":[{"edge_id":str(i),"text":"y"*1200} for i in range(50)],"limitations":[]}})
    compact=build_compact_reasoner_context(bundle)
    assert compact["macro_context_status"]["upcoming_release_events"]==events
    assert compact["macro_context_status"]["actual_observations"]==actuals
    assert compact["macro_context_status"].get("source_coverage") is None
    assert "macro_evidence_graph" not in compact
    assert "actual_bea_pce" in compact["evidence_registry"]
    assert "macro actuals must cite their evidence id" in render_local_agent_system_brief(bundle).lower()


def test_local_agent_receives_forecast_ledger_status():
 packet={"instrument":"EURUSD","as_of":"2026-11-28T10:00:00Z","forecast_ledger":{"status":"PERSISTED_AND_READ_BACK","records":[{"forecast_id":"fc_123"}]}}
 result=build_local_agent_perception(runtime_packet=packet)
 assert result["forecast_ledger"]["status"]=="PERSISTED_AND_READ_BACK"


def test_local_agent_receives_integrated_decision_research_telemetry():
    telemetry={"decision_revision_history":{"records":[{"revision_id":"REV-1"}]},"abstention_review":{"abstention_count":2},"event_overlap_analysis":{"overlap_count":1},"research_issue_prioritization":{"items":[{"issue_id":"GATE:PORTFOLIO_RISK"}]}}
    result=build_local_agent_perception(runtime_packet={"instrument":"EURUSD","as_of":"2026-11-28T10:00:00Z","research_telemetry":telemetry})
    assert result["research_telemetry"]==telemetry
    assert result["schema_version"]=="local-agent-perception/0.8.0"
    assert result["execution_authorized"] is False


def test_compact_reasoner_context_bounds_history_and_keeps_only_visible_citations():
    features=[{"time":f"2026-12-01T00:{index%60:02d}:00Z","close":index,
        "large_detail":"x"*500} for index in range(120)]
    news_items=[{"evidence_id":f"NEWS-{index}","title":f"headline {index}",
        "summary":"claim "*100,"available_at":f"2026-12-01T00:{index:02d}:00Z"} for index in reversed(range(30))]
    knowledge=[{"evidence_id":f"DOC-{index}","text":"source rule "*1000,"verified":True} for index in range(20)]
    perception=build_local_agent_perception(runtime_packet={
        "instrument":"XAUUSD","as_of":"2026-12-03T10:00:00Z",
        "context":{"schema_version":"market-state/0.1.0","as_of":"2026-12-03T10:00:00Z",
            "timeframes":{"M15":{"features":features,"confirmed_swings":[{"evidence_id":f"SW-{i}"} for i in range(12)]}}},
        "news_evidence":{"schema_version":"news-evidence-view/0.1.0","status":"AVAILABLE",
            "as_of":"2026-12-03T10:00:00Z","items":news_items},
        "scenarios":{"items":[{"scenario_id":"SC-1","evidence_ids":["SC-EVIDENCE-1"]}]},
        "multiscale_analysis_memory":{"periods":{"daily":[{"period_key":str(i)} for i in range(20)]}},
    },knowledge_evidence=knowledge)

    compact=build_compact_reasoner_context(perception)
    visible=set(compact["evidence_registry"])
    assert compact["context_char_count"]<=REASONER_CONTEXT_CHAR_LIMIT
    assert compact["market_state"]["timeframes"]["M15"]["features"][-1]["close"]==119
    assert compact["market_state"]["timeframes"]["M15"]["omitted_feature_rows"]>=117
    assert len(compact["news_evidence"]["items"])<=8
    assert len(compact["knowledge_evidence"])<=6
    assert "NEWS-0" not in visible and "NEWS-29" in visible
    assert "DOC-0" in visible and "DOC-19" not in visible
    assert "SC-EVIDENCE-1" in visible
    assert visible==set(_collect_visible_evidence_ids({k:v for k,v in compact.items() if k not in {"evidence_registry","context_char_count"}}))
    oversized=dict(perception)
    oversized["decision_methodology_attribution"]={"records":[{"evidence_id":"OMITTED-ONLY","details":"large "*4000}]}
    shrunk=build_compact_reasoner_context(oversized)
    assert shrunk["compression"]["omitted_section_count"]>0
    assert "OMITTED-ONLY" not in shrunk["evidence_registry"]


def test_local_review_history_and_outcomes_stay_within_reasoner_context_budget():
    huge="x"*5000
    reviews={"schema_version":"local-review-history/0.1.0","instrument":"XAUUSD","as_of":"2026-12-01T10:00:00Z","review_count":3,"reviews":[{"as_of":"2026-11-30T10:00:00Z","packet_hash":"a"*64,"status":"VALIDATED_REVIEW_ONLY","primary_hypothesis":huge,"scenarios":[{"label":huge,"direction":"BULLISH","time_horizon":huge,"trigger":huge,"invalidation":huge} for _ in range(3)],"observed_facts":[huge],"alternative_hypotheses":[huge],"uncertainties":[huge],"missing_data":[huge],"no_trade_conditions":[huge]} for _ in range(3)]}
    probes={"schema_version":"local-review-scenario-outcomes/0.1.0","as_of":"2026-12-01T10:00:00Z","diagnostic_timeframe":"H1","horizon_bars":[1,3,5],"outcomes":[{"review_as_of":"2026-11-30T10:00:00Z","scenario_label":huge,"scenario_direction":"BULLISH","horizon_bars":h,"status":"MATURE","alignment":True,"directional_return":0.01} for h in (1,3,5) for _ in range(20)],"skipped":[]}
    perception=build_local_agent_perception(runtime_packet={"instrument":"XAUUSD","as_of":"2026-12-01T11:00:00Z","prior_local_review_history":reviews,"local_review_scenario_outcomes":probes})
    context=build_compact_reasoner_context(perception)
    assert context["context_char_count"]<=REASONER_CONTEXT_CHAR_LIMIT
    assert context["local_review_scenario_outcomes"]["summary_by_horizon"]["1"]["mature_count"]==20
