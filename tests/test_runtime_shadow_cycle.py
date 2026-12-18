from market_intelligence.runtime_shadow_cycle import run_runtime_shadow_cycle
def test_cycle_missing_partitions_fails_closed(tmp_path):
 try:run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15",),market_data_root=tmp_path)
 except FileNotFoundError:pass
 else:raise AssertionError("missing data must fail closed")


def test_cycle_rejects_naive_cutoff_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15",),as_of="2026-11-27T12:00:00",market_data_root=tmp_path)
    except ValueError as exc:
        assert "timezone-aware" in str(exc)
    else:
        raise AssertionError("naive cutoff must be rejected")


def test_cycle_rejects_duplicate_timeframes_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15","M15"),market_data_root=tmp_path)
    except ValueError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate timeframe must be rejected")


def test_cycle_rejects_empty_symbol_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="",timeframes=("M15",),market_data_root=tmp_path)
    except ValueError as exc:
        assert "symbol" in str(exc)
    else:
        raise AssertionError("empty symbol must be rejected")


def test_gate_advisory_coverage_counts():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    s=_aggregate_cycle_gates(veto={'status':'PASS','blockers':[]},freshness={'status':'PASS','blockers':[]},event_risk={'status':'NOT_APPLICABLE'},decision={'classification':'NO_TRADE'},risk_review={'status':'NOT_APPLICABLE'},portfolio_guard={'status':'NOT_RUN'},portfolio_stress={'status':'NOT_RUN'},evidence_ledger={'status':'SYNTHESIZED'},scenarios={'candidates':[{'scenario_id':'s'}]},scenario_lifecycle=[{'status':'AWAITING_TRIGGER'}],forecasts={'forecast_count':4},decision_memory={'status':'RECORDED'})
    assert s['advisory_coverage']['scenario_candidates']==1
    assert s['advisory_coverage']['forecast_count']==4
    assert s['advisory_coverage']['scenario_lifecycle_states']['AWAITING_TRIGGER']==1
    assert s['execution_authorized'] is False


def test_runtime_cycle_wires_descriptive_scenario_ranking_into_packet():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    assert 'rank_conditional_scenarios' in source
    assert 'scenario_ranking=rank_conditional_scenarios' in source
    assert '"scenario_ranking":scenario_ranking' in source
    assert '"execution_authorized":False' in source or "'execution_authorized': False" in source


def test_risk_review_precedes_and_constrains_decision_memory_persistence():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    risk_index=source.index('    risk_review=run_candidate_risk_review(')
    memory_index=source.index('    memory_result=persist_shadow_assessment(')
    assert risk_index < memory_index
    assert 'risk_review=risk_review' in source
    assert '"risk_constrained_disposition":risk_constrained_disposition' in source


def test_immutable_decision_memory_conflict_blocks_cycle_gate():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},
        freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},
        decision={"classification":"NO_TRADE"},
        risk_review={"status":"NOT_APPLICABLE"},
        portfolio_guard={"status":"NOT_RUN"},
        portfolio_stress={"status":"NOT_RUN"},
        evidence_ledger={"status":"SYNTHESIZED"},
        decision_memory={"status":"IMMUTABLE_RECORD_CONFLICT","risk_status":"NOT_ASSESSED"},
    )
    assert summary["status"]=="BLOCKED"
    assert "DECISION_MEMORY" in summary["blockers"]


def test_historical_decision_outcomes_are_wired_to_packet_and_perception():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    perception=Path('src/market_intelligence/local_agent_perception.py').read_text(encoding='utf-8')
    assert 'attribute_shadow_decisions(historical_decisions,bars_by_tf' in source
    assert 'summarize_decision_feedback(decision_outcome_rows' in source
    assert 'classify_batch(mature_decision_rows' in source
    assert '"decision_outcome_attribution":decision_outcome_attribution' in source
    assert '"decision_feedback_summary":decision_feedback_summary' in source
    assert '"decision_error_taxonomy":decision_error_taxonomy' in source
    assert '"decision_outcome_attribution":runtime_packet.get("decision_outcome_attribution")' in perception
    assert 'build_multiscale_analysis_memory(' in source
    assert 'attribute_local_review_scenarios(' in source
    assert '"local_review_scenario_outcomes":local_review_scenario_outcomes' in source
    assert '"multiscale_analysis_memory":multiscale_analysis_memory' in source
    assert '"multiscale_analysis_memory":runtime_packet.get("multiscale_analysis_memory")' in perception
    assert 'load_cftc_cot_evidence(' in source
    assert '"cftc_positioning":cftc_positioning' in source
    assert '"cftc_positioning":runtime_packet.get("cftc_positioning")' in perception
    assert 'daily, weekly and monthly historical analysis memory' in perception
    assert '"risk_constrained_disposition":runtime_packet.get("risk_constrained_disposition")' in perception


def test_methodology_attribution_reads_only_persisted_decision_evidence():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    bridge=Path('src/market_intelligence/runtime_decision_memory_bridge.py').read_text(encoding='utf-8')
    assert 'methodology_evidence=combined_methodology_evidence' in source
    assert 'attribute_decision_methodologies(historical_decisions,methodology_evidence_rows' in source
    assert '"decision_methodology_attribution":decision_methodology_attribution' in source
    assert '_persistable_methodology_evidence(methodology_evidence' in bridge


def test_historical_feedback_joins_by_decision_id_not_scenario_id():
    from market_intelligence.runtime_shadow_cycle import _build_historical_decision_feedback
    decisions=[
        {
            "decision_id":"d1","decision_at":"2026-11-27T10:00:00Z",
            "decision_type":"DEFER","decision_source_classification":"TRADE_CANDIDATE",
            "direction":"BULLISH","timeframe":"H1","regime":"TREND",
            "risk_assessment":{"status":"BLOCKED"},
            "scenario_refs":[{"scenario_id":"SC-old","status":"SELECTED_CONDITIONAL"}],
        },
        {"decision_id":"future","decision_at":"2026-11-27T13:00:00Z","decision_type":"NO_TRADE"},
    ]
    attribution={
        "records":[
            {"decision_id":"d1","status":"MATURE","horizon_bars":1,"alignment":True},
            {"decision_id":"d1","status":"IMMATURE","horizon_bars":3,"alignment":None},
        ],
        "skipped":[],
    }
    result=_build_historical_decision_feedback(decisions,attribution,as_of="2026-11-27T12:00:00Z")
    assert result["decision_count"]==1
    row=result["records"][0]
    assert row["decision_id"]=="d1"
    assert row["market_classification"]=="TRADE_CANDIDATE"
    assert row["decision_disposition"]=="DEFER"
    assert row["risk_assessment_status"]=="BLOCKED"
    assert row["status"]=="PARTIALLY_MATURE"
    assert row["mature_observation_count"]==1
    assert row["immature_observation_count"]==1
    assert result["match_policy"]=="EXACT_DECISION_ID_TO_FORWARD_BAR_ATTRIBUTION"


def test_decision_memory_history_is_cutoff_filtered_before_summaries():
    from market_intelligence.runtime_shadow_cycle import _filter_decision_memory_as_of
    records=[
        {"decision_id":"past","decision_at":"2026-11-27T09:00:00Z"},
        {"decision_id":"equal-offset","decision_at":"2026-11-27T11:00:00+01:00"},
        {"decision_id":"future","decision_at":"2026-11-27T11:01:00+01:00"},
    ]
    visible=_filter_decision_memory_as_of(records,as_of="2026-11-27T10:00:00Z")
    assert [row["decision_id"] for row in visible]==["past","equal-offset"]


def test_decision_memory_history_rejects_naive_timestamp():
    import pytest
    from market_intelligence.runtime_shadow_cycle import _filter_decision_memory_as_of
    with pytest.raises(ValueError):
        _filter_decision_memory_as_of([{"decision_id":"bad","decision_at":"2026-11-27T10:00:00"}],as_of="2026-11-27T12:00:00Z")


def test_local_knowledge_is_retrieved_before_decision_memory_persistence():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    retrieval_index=source.index('knowledge_result=retrieve_local_knowledge(')
    coverage_index=source.index('methodology_coverage=assess_methodology_evidence(combined_methodology_evidence')
    persistence_index=source.index('memory_result=persist_shadow_assessment(')
    assert retrieval_index < coverage_index < persistence_index
    assert 'methodology_evidence=combined_methodology_evidence' in source


def test_local_knowledge_provenance_is_included_in_runtime_packet():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    bridge=Path('src/market_intelligence/runtime_decision_memory_bridge.py').read_text(encoding='utf-8')
    retrieval=Path('src/market_intelligence/knowledge_retrieval_local.py').read_text(encoding='utf-8')
    assert '"knowledge_retrieval":knowledge_result' in source
    assert 'knowledge_evidence=knowledge_result.get("items",[])' in source
    assert '_persistable_methodology_evidence(methodology_evidence' in bridge
    assert 'missing_available_at' in retrieval
    assert 'Ingestion/processed timestamps are not substituted' in retrieval


def test_methodology_attribution_consumes_outcomes_from_exact_decision_records():
    from pathlib import Path
    source=Path('src/market_intelligence/runtime_shadow_cycle.py').read_text(encoding='utf-8')
    assert 'decision_methodology_attribution=attribute_decision_methodologies(historical_decisions,methodology_evidence_rows,as_of=cutoff,decision_outcomes=decision_outcome_rows)' in source


def test_trade_candidate_risk_gate_fail_closed_when_review_not_passed():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},
        risk_review={"status":"NOT_RUN","reason_codes":["INPUTS_MISSING"]},
        portfolio_guard={"status":"NOT_RUN"},portfolio_stress={"status":"NOT_RUN"},
        evidence_ledger={"status":"SYNTHESIZED"})
    gate=next(x for x in summary["gates"] if x["gate"]=="CANDIDATE_RISK")
    assert gate["status"]=="BLOCKED"
    assert summary["status"]=="BLOCKED"
    assert "CANDIDATE_RISK" in summary["blockers"]


def test_trade_candidate_risk_gate_accepts_shadow_review_only_pass():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},
        risk_review={"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]},
        portfolio_guard={"status":"NOT_RUN"},portfolio_stress={"status":"NOT_RUN"},
        evidence_ledger={"status":"SYNTHESIZED"})
    gate=next(x for x in summary["gates"] if x["gate"]=="CANDIDATE_RISK")
    assert gate["status"]=="PASS_FOR_SHADOW_REVIEW"
    assert summary["execution_authorized"] is False
    assert summary["order_submission_allowed"] is False
    assert summary["live_trading_enabled"] is False


def test_trade_candidate_requires_portfolio_guard_pass_and_stress_pass():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},
        risk_review={"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]},
        portfolio_guard={"status":"NOT_RUN","blockers":[]},portfolio_stress={"status":"NOT_RUN","blockers":[]},
        evidence_ledger={"status":"SYNTHESIZED"})
    assert summary["status"]=="BLOCKED"
    assert "PORTFOLIO_RISK" in summary["blockers"]
    assert "PORTFOLIO_STRESS" in summary["blockers"]


def test_non_candidate_review_does_not_require_portfolio_admission():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},decision={"classification":"NO_TRADE"},
        risk_review={"status":"NOT_APPLICABLE"},portfolio_guard={"status":"NOT_RUN"},
        portfolio_stress={"status":"NOT_RUN"},evidence_ledger={"status":"SYNTHESIZED"})
    assert "PORTFOLIO_RISK" not in summary["blockers"]
    assert "PORTFOLIO_STRESS" not in summary["blockers"]


def test_trade_candidate_blocks_unrun_quality_freshness_and_event_gates():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"NOT_RUN","blockers":["QUALITY_NOT_ASSESSED"]},
        freshness={"status":"NOT_RUN","blockers":["FRESHNESS_NOT_ASSESSED"]},
        event_risk={"status":"NOT_RUN","reason":"calendar unavailable"},
        decision={"classification":"TRADE_CANDIDATE"},
        risk_review={"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]},
        portfolio_guard={"status":"PASS","blockers":[]},portfolio_stress={"status":"PASS","blockers":[]},
        evidence_ledger={"status":"SYNTHESIZED"})
    assert summary["status"]=="BLOCKED"
    assert {"DATA_QUALITY","CONTEXT_FRESHNESS","EVENT_RISK"}.issubset(set(summary["blockers"]))
    assert summary["candidate_admission"]=="BLOCKED"
    assert summary["execution_authorized"] is False


def test_candidate_gate_summary_explicitly_marks_review_only_admission():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(
        veto={"status":"PASS","blockers":[]},freshness={"status":"PASS","blockers":[]},
        event_risk={"status":"NOT_APPLICABLE"},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},
        risk_review={"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]},
        portfolio_guard={"status":"PASS"},portfolio_stress={"status":"PASS"},
        evidence_ledger={"status":"SYNTHESIZED"},
        scenarios={"candidates":[{"scenario_id":"S1","timeframe":"H1"}]},
        scenario_lifecycle=[{"scenario_id":"S1","status":"AWAITING_TRIGGER"}],
        forecasts={"forecast_count":1,"forecasts":[{"forecast_id":"F1","scenario_id":"S1","timeframe":"H1"}]},
        scenario_forecast_linkage={"links":[{"scenario_id":"S1","association_count":1,"status":"LINKED"}]},
        forecast_ledger={"status":"PERSISTED_AND_READ_BACK","records":[{"forecast_id":"fc_S1","scenario_id":"S1","timeframe":"H1","record_type":"FORECAST"}]})
    assert summary["status"]=="REVIEW_ONLY_READY"
    assert summary["candidate_admission"]=="REVIEW_ONLY"
    assert summary["execution_authorized"] is False
    assert summary["order_submission_allowed"] is False
    assert summary["live_trading_enabled"] is False


def test_runtime_constructs_scenario_selection_audit_before_packet_and_agent():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assignment=source.index("scenario_selection_audit=audit_scenario_selection(")
    packet=source.index('"scenario_selection_audit":scenario_selection_audit')
    assert assignment < packet
    assert "scenario_forecast_linkage=scenario_forecast_linkage" in source


def test_runtime_constrains_decision_before_immutable_memory_persistence():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    preview=source.index("admission_preview=_aggregate_cycle_gates(")
    final_decision=source.index('final_decision.update({"market_classification":market_classification')
    persistence=source.index("memory_result=persist_shadow_assessment(")
    assert preview < final_decision < persistence
    assert '"classification":"DEFER"' in source
    assert '"candidate_admission":"BLOCKED"' in source


def test_runtime_post_persistence_gate_conflict_suppresses_final_candidate():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert "post_persist_admission_blocked=" in source
    assert '"persistence_consistency":"BLOCKED"' in source
    assert '"final_gate_blockers":gate_summary.get("blockers",[])' in source


def test_runtime_portfolio_snapshot_timestamp_requires_timezone_and_cutoff():
    from market_intelligence.runtime_shadow_cycle import _validate_runtime_snapshot_timestamp
    cutoff="2026-11-28T12:00:00Z"
    assert _validate_runtime_snapshot_timestamp("2026-11-28T11:00:00Z",as_of=cutoff,label="PORTFOLIO",max_age_seconds=7200)["status"]=="PASS"
    assert _validate_runtime_snapshot_timestamp("2026-11-28T13:00:00Z",as_of=cutoff,label="PORTFOLIO",max_age_seconds=7200)["reason"]=="PORTFOLIO_SNAPSHOT_AFTER_CUTOFF"
    assert _validate_runtime_snapshot_timestamp("2026-11-28T11:00:00",as_of=cutoff,label="PORTFOLIO",max_age_seconds=7200)["reason"]=="PORTFOLIO_TIMESTAMP_INVALID"
    assert _validate_runtime_snapshot_timestamp(None,as_of=cutoff,label="PORTFOLIO",max_age_seconds=7200)["status"]=="NOT_RUN"


def test_runtime_portfolio_and_stress_snapshots_are_required_before_gate_pass():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert "portfolio_snapshot_validation=_validate_runtime_snapshot_timestamp(portfolio_observed_at" in source
    assert "portfolio_stress_validation=_validate_runtime_snapshot_timestamp(portfolio_stress_observed_at" in source
    assert "portfolio_positions is not None and portfolio_snapshot_validation[\"status\"]==\"PASS\"" in source
    assert "portfolio_stress_scenarios is not None and portfolio_stress_validation[\"status\"]==\"PASS\"" in source


def test_aggregate_gate_malformed_inputs_are_fail_closed():
    from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates
    summary=_aggregate_cycle_gates(veto=None,freshness=None,event_risk=None,decision=None,risk_review=None,portfolio_guard=None,portfolio_stress=None,evidence_ledger=None)
    assert summary["status"]=="BLOCKED"
    assert {"DATA_QUALITY","CONTEXT_FRESHNESS","EVENT_RISK","DECISION","EVIDENCE_LEDGER"}.issubset(set(summary["blockers"]))
    assert summary["execution_authorized"] is False


def test_runtime_normalizes_timeframe_names_before_duplicate_check():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert 'timeframes=tuple(tf.strip().upper() for tf in timeframes)' in source
    assert 'duplicate timeframes are not allowed after normalization' in source
    assert 'inspect_bar_timestamps(frame["time"].tolist())' in source


def test_macro_context_loader_excludes_future_artifacts(monkeypatch,tmp_path):
    import json
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    _load_optional_macro_evidence_graph=runtime._load_optional_macro_evidence_graph
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    folder=tmp_path/"macro";folder.mkdir()
    (folder/"macro_context.json").write_text(json.dumps({"as_of":"2026-11-28T13:00:00Z","status":"AVAILABLE"}),encoding="utf-8")
    status,graph=_load_optional_macro_evidence_graph(as_of="2026-11-28T12:00:00Z")
    assert status["status"]=="NOT_AVAILABLE"
    assert status["reason"]=="MACRO_CONTEXT_CUTOFF_AFTER_RUNTIME_CUTOFF"
    assert graph is None


def test_macro_context_loader_reports_missing_artifact(monkeypatch,tmp_path):
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    _load_optional_macro_evidence_graph=runtime._load_optional_macro_evidence_graph
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    status,graph=_load_optional_macro_evidence_graph(as_of="2026-11-28T12:00:00Z")
    assert status["status"]=="NOT_AVAILABLE"
    assert graph is None


def test_macro_context_exposes_only_cutoff_known_upcoming_releases(monkeypatch,tmp_path):
    import json
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    from datetime import datetime, timezone
    from market_intelligence.bea_calendar import parse_bea_release_schedule
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    folder=tmp_path/"macro";folder.mkdir()
    html=b'''<table><thead><tr><th>Year 2026</th></tr></thead><tbody>
    <tr><td class="scheduled-date"><div class="release-date">December 23</div><small>8:30 AM</small></td>
    <td><span>N</span><span>ews</span></td><td class="release-title">Personal Income and Outlays</td></tr>
    </tbody></table>'''
    events,_=parse_bea_release_schedule(html,retrieved_at=datetime(2026,12,18,12,tzinfo=timezone.utc))
    event=events[0]
    payload={"as_of":"2026-12-18T12:05:00Z","status":"AVAILABLE",
        "source_observations":[],"features":[],
        "release_calendar_events":[event],
        "bea_release_calendar":{"upcoming_events":[event]}}
    (folder/"macro_context.json").write_text(json.dumps(payload),encoding="utf-8")
    status,graph=runtime._load_optional_macro_evidence_graph(as_of="2026-12-18T12:10:00Z")
    assert status["status"]=="AVAILABLE"
    assert status["upcoming_release_events"]==[{
        "event_id":event["event_id"],"event_title":event["event_title"],"provider":"BEA",
        "scheduled_at":event["scheduled_at"],"scheduled_timezone":"America/New_York",
        "available_at":event["available_at"],"source_id":event["source_id"],"event_status":"SCHEDULED"}]
    assert graph["node_count"]>=1


def test_macro_context_excludes_already_scheduled_releases_from_upcoming_summary(monkeypatch,tmp_path):
    import json
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    from datetime import datetime, timezone
    from market_intelligence.bea_calendar import parse_bea_release_schedule
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    folder=tmp_path/"macro";folder.mkdir()
    html=b'''<table><thead><tr><th>Year 2026</th></tr></thead><tbody>
    <tr><td class="scheduled-date"><div class="release-date">December 17</div><small>8:30 AM</small></td>
    <td><span>N</span><span>ews</span></td><td class="release-title">Personal Income and Outlays</td></tr>
    </tbody></table>'''
    events,_=parse_bea_release_schedule(html,retrieved_at=datetime(2026,12,18,12,10,tzinfo=timezone.utc))
    event=events[0]
    payload={"as_of":"2026-12-18T12:10:00Z","status":"AVAILABLE",
        "source_observations":[],"features":[],
        "release_calendar_events":[event],"bea_release_calendar":{"upcoming_events":[event]}}
    (folder/"macro_context.json").write_text(json.dumps(payload),encoding="utf-8")
    status,_=runtime._load_optional_macro_evidence_graph(as_of="2026-12-18T12:10:00Z")
    assert status["status"]=="AVAILABLE"
    assert status["upcoming_release_events"]==[]


def test_macro_actual_compactor_preserves_source_fields_and_newest_cutoff_records():
    import market_intelligence.runtime_shadow_cycle as runtime
    payload={"event_id":"BEA:PIO:2026-10","metric_id":"BEA_PCE_PRICE_INDEX_MOM",
        "measure_definition":"PCE index monthly change","value":"0.3","unit":"PERCENT",
        "reference_period":"2026-10","release_stage":"INITIAL",
        "seasonal_adjustment":"AS_PUBLISHED_NOT_ASSERTED","rate_basis":"PERCENT_CHANGE_FROM_PRECEDING_MONTH",
        "release_verification_id":"v"*64,"source_evidence_sha256":"a"*64,
        "source_reference":"https://www.bea.gov/news/example"}
    graph={"nodes":[{"node_id":"macro_node_1","node_type":"MACRO_ACTUAL_OBSERVATION",
        "source_identity":"actual_1","available_at":"2026-12-18T12:00:00Z","payload":payload}]}
    rows=runtime._compact_macro_actual_observations(graph)
    assert rows==[{"evidence_id":"actual_1","node_id":"macro_node_1",
        "event_id":"BEA:PIO:2026-10","metric_id":"BEA_PCE_PRICE_INDEX_MOM",
        "measure_definition":"PCE index monthly change","value":"0.3","unit":"PERCENT",
        "reference_period":"2026-10","release_stage":"INITIAL",
        "seasonal_adjustment":"AS_PUBLISHED_NOT_ASSERTED",
        "rate_basis":"PERCENT_CHANGE_FROM_PRECEDING_MONTH","available_at":"2026-12-18T12:00:00Z",
        "release_verification_id":"v"*64,"source_evidence_sha256":"a"*64,
        "source_reference":"https://www.bea.gov/news/example"}]


def test_explicit_forecast_template_persists_and_reads_back_append_only_record(monkeypatch,tmp_path):
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    _persist_configured_forecast_template=runtime._persist_configured_forecast_template
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    cutoff="2026-11-28T12:00:00Z"
    scenario={"scenario_id":"S1","timeframe":"H1","trigger":{"field":"close","operator":"gt","value":1.1},"invalidation":{"field":"close","operator":"lt","value":1.0},"evidence":[{"available_at":"2026-11-28T11:59:00Z","close":1.11}]}
    evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.12,"observation_policy":"last_closed_bar_available_by_horizon_end"}
    template={"schema_version":"forecast-template/0.1.0","scenario_id":"S1","timeframe":"H1","model_version":"miats-review/1.0","hypothesis":"BULLISH","statement":"Close above the predeclared threshold by the horizon end","trigger":scenario["trigger"],"invalidation":scenario["invalidation"],"horizon_start_at":cutoff,"horizon_end_at":"2026-11-28T13:00:00Z","evaluation":evaluation}
    result=_persist_configured_forecast_template(instrument="EURUSD",cutoff=cutoff,scenarios={"candidates":[scenario]},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},lifecycle_by_scenario={"S1":{"status":"AWAITING_TRIGGER"}},templates=[template],quality_status="PASS",freshness_status="PASS",event_status="PASS")
    assert result["status"]=="PERSISTED_AND_READ_BACK"
    assert result["records"][0]["scenario_id"]=="S1"
    assert result["records"][0]["record_type"]=="FORECAST"


def test_forecast_template_mismatch_and_upstream_gate_failure_never_persist(monkeypatch,tmp_path):
    import market_intelligence.runtime_shadow_cycle as runtime
    from dataclasses import replace
    _persist_configured_forecast_template=runtime._persist_configured_forecast_template
    monkeypatch.setattr(runtime,"settings",replace(runtime.settings,data_dir=tmp_path))
    cutoff="2026-11-28T12:00:00Z"
    scenario={"scenario_id":"S1","timeframe":"H1","trigger":"break above 1.1","invalidation":"close below 1.0","evidence":[{"available_at":"2026-11-28T11:59:00Z","close":1.11}]}
    template={"schema_version":"forecast-template/0.1.0","scenario_id":"S1","timeframe":"H1","model_version":"v1","hypothesis":"BULLISH","statement":"threshold","trigger":"wrong trigger","invalidation":scenario["invalidation"],"horizon_start_at":cutoff,"horizon_end_at":"2026-11-28T13:00:00Z","evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.12}}
    args=dict(instrument="EURUSD",cutoff=cutoff,scenarios={"candidates":[scenario]},decision={"classification":"TRADE_CANDIDATE","selected_scenario_id":"S1"},lifecycle_by_scenario={"S1":{"status":"AWAITING_TRIGGER"}},templates=[template],quality_status="PASS",freshness_status="PASS",event_status="PASS")
    assert _persist_configured_forecast_template(**args)["rejected"][0]["reason"]=="TEMPLATE_TRIGGER_INVALIDATION_MISMATCH"
    args["quality_status"]="PASS_WITH_WARNINGS"
    assert _persist_configured_forecast_template(**args)["rejected"][0]["reason"]=="UPSTREAM_DATA_GATE_NOT_PASS"
    assert not list((tmp_path/"forecast_ledger").glob("forecasts/*.json")) if (tmp_path/"forecast_ledger").exists() else True


def test_forecast_ledger_is_wired_into_preview_final_gates_and_persistence():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert 'forecast_ledger=forecast_ledger_bridge' in source
    assert 'persisted_forecast_records=forecast_ledger_bridge.get("records",[])' in source
    assert 'forecast_root=settings.data_dir/"forecast_ledger"' in source
    assert '"forecast_ledger":forecast_ledger_bridge' in source
    assert 'FORECAST_LEDGER_PERSISTENCE' in source


def test_forecast_template_bridge_does_not_persist_when_selected_scenario_is_abstained():
    from market_intelligence.runtime_shadow_cycle import _persist_configured_forecast_template
    result=_persist_configured_forecast_template(instrument="EURUSD",cutoff="2026-11-28T12:00:00Z",scenarios={"candidates":[]},decision={"classification":"DEFER"},lifecycle_by_scenario={},templates=[],quality_status="PASS",freshness_status="PASS",event_status="PASS")
    assert result["status"]=="NOT_APPLICABLE"
    assert result["records"]==[]


def test_runtime_snapshot_requires_explicit_positive_source_freshness_policy():
    from market_intelligence.runtime_shadow_cycle import _validate_runtime_snapshot_timestamp
    cutoff="2026-11-28T12:00:00Z"
    stamp="2026-11-28T11:00:00Z"
    missing=_validate_runtime_snapshot_timestamp(stamp,as_of=cutoff,label="PORTFOLIO")
    assert missing["status"]=="NOT_RUN"
    assert missing["reason"]=="PORTFOLIO_MAX_AGE_POLICY_NOT_CONFIGURED"
    stale=_validate_runtime_snapshot_timestamp(stamp,as_of=cutoff,label="PORTFOLIO",max_age_seconds=1800)
    assert stale["status"]=="BLOCKED"
    assert stale["reason"]=="PORTFOLIO_SNAPSHOT_STALE"


def test_runtime_local_reasoner_is_opt_in_advisory_only_and_not_part_of_risk_gates():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    invocation=source.index("local_reasoner_result=invoke_local_model(")
    packet=source.index('"local_reasoner_result":local_reasoner_result')
    assert invocation < packet
    assert 'role"]="ADVISORY_ONLY"' in source
    assert 'if invoke_local_model:' in source
    assert '"execution_authorized":False' in source
    assert '"live_trading_enabled":False' in source
    risk_start=source.index("risk_review=run_candidate_risk_review(")
    assert risk_start < invocation
    assert 'candidate_admission' in source
    assert 'local_reasoner_timeout_seconds=180' in source
    assert 'prepare_local_agent_request(reasoner_context)' in source
    runner=Path("src/market_intelligence/runtime_shadow_runner_cli.py").read_text(encoding="utf-8")
    assert '"--local-reasoner-timeout-seconds",type=float,default=180' in runner


def test_runtime_local_reasoner_call_is_not_an_authorization_or_decision_mutator():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    block=source[source.index("local_reasoner_request=None"):source.index('packet={"schema_version":"runtime-shadow-cycle/')]
    assert 'decision["classification"]' not in block
    assert 'risk_review=' not in block
    assert 'execution_authorized"]=False' in block


def test_runtime_portfolio_snapshot_max_age_policy_is_forwarded_to_gate_helper():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    signature=source[source.index("def run_runtime_shadow_cycle"):source.index("\n    cutoff=",source.index("def run_runtime_shadow_cycle"))]
    assert "portfolio_max_age_seconds=None" in signature
    assert "portfolio_stress_max_age_seconds=None" in signature
    assert '_validate_runtime_snapshot_timestamp(portfolio_observed_at,as_of=cutoff,label="PORTFOLIO",max_age_seconds=portfolio_max_age_seconds)' in source
    assert '_validate_runtime_snapshot_timestamp(portfolio_stress_observed_at,as_of=cutoff,label="PORTFOLIO_STRESS",max_age_seconds=portfolio_stress_max_age_seconds)' in source


def test_a396_a409_research_telemetry_is_built_after_gates_and_included_in_packet():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    gate=source.index("gate_summary=_aggregate_cycle_gates(")
    telemetry=source.index("research_telemetry=build_decision_research_telemetry(")
    perception=source.index("perception=build_local_agent_perception(")
    packet=source.index('"research_telemetry":research_telemetry',source.index('packet={"schema_version":"runtime-shadow-cycle/'))
    assert gate < telemetry < perception < packet
    assert '"research_telemetry":research_telemetry' in source
    assert "build_decision_research_telemetry" in source
    assert '"execution_authorized":False' in source


def test_research_telemetry_is_not_an_authoritative_gate_input():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    aggregate=source[source.index("def _aggregate_cycle_gates"):source.index("def run_runtime_shadow_cycle")]
    assert "research_telemetry" not in aggregate
    helper=Path("src/market_intelligence/decision_research_runtime.py").read_text(encoding="utf-8")
    assert '"execution_authorized": False' in helper
    assert '"learning_enabled": True' not in helper


def test_paper_decision_feedback_and_valuation_are_in_the_persisted_runtime_packet():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    packet=source[source.index('packet={"schema_version":"runtime-shadow-cycle/') :]
    assert '"paper_execution_performance":paper_execution_performance' in packet
    assert '"paper_monetary_valuation":paper_monetary_valuation' in packet
    assert '"paper_decision_feedback":paper_decision_feedback' in packet
