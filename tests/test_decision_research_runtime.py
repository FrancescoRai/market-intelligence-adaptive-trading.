"""Contract regressions for the A396-A409 read-only research telemetry composer."""
from market_intelligence.decision_research_runtime import build_decision_research_telemetry


def test_research_telemetry_composes_revision_feedback_abstention_and_event_artifacts(tmp_path):
    cutoff="2026-11-28T12:00:00Z"
    decision={
        "decision_id":"D-RESEARCH-1","instrument":"EURUSD",
        "decision_at":"2026-11-28T10:00:00Z","information_cutoff":"2026-11-28T09:59:00Z",
        "decision_type":"NO_TRADE","decision_source_classification":"NO_TRADE",
        "direction":"NEUTRAL","regime":"RANGE",
        "risk_assessment":{"status":"NOT_ASSESSED","reason_codes":["RISK_REVIEW_NOT_SUPPLIED"]},
        "admission_assessment":{"status":"NOT_APPLICABLE","blockers":["DATA_QUALITY"]},
        "evidence_refs":[{"ref_id":"EV-H1","evidence_id":"EV-H1","methodology":"PRICE_ACTION",
                          "source_group":"OHLC-H1","source":"local-parquet",
                          "available_at":"2026-11-28T09:58:00Z"}],
        "scenario_refs":[{"scenario_id":"S1","status":"NOT_SELECTED"}],
    }
    outcome={
        "decision_id":"D-RESEARCH-1","decision_as_of":"2026-11-28T10:00:00Z",
        "as_of":"2026-11-28T10:00:00Z","observed_at":"2026-11-28T11:00:00Z",
        "status":"MATURE","horizon_bars":3,"classification":"NO_TRADE",
        "market_classification":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1",
        "regime":"RANGE","risk_assessment_status":"NOT_ASSESSED",
        "abstention_supported":True,"reference_price":1.1,
        "observed_close":1.101,"directional_change_pct":0.090909,
        "alignment":None,
    }
    event_risk={
        "status":"PASS","calendar_snapshot":{"snapshot_valid":True,"source_as_of":"2026-11-28T11:59:00Z"},
        "excluded":[],"events":[
            {"event_id":"EV-A","start":"2026-11-28T13:00:00+00:00","end":"2026-11-28T14:00:00+00:00",
             "window_start":"2026-11-28T13:00:00+00:00","window_end":"2026-11-28T14:00:00+00:00",
             "scheduled_at":"2026-11-28T13:30:00+00:00"},
            {"event_id":"EV-B","start":"2026-11-28T13:30:00Z","end":"2026-11-28T14:30:00Z",
             "window_start":"2026-11-28T13:30:00Z","window_end":"2026-11-28T14:30:00Z",
             "scheduled_at":"2026-11-28T14:00:00Z"},
        ],
    }
    telemetry=build_decision_research_telemetry(
        instrument="EURUSD",cutoff=cutoff,memory_root=tmp_path,
        historical_decisions=[decision],outcome_rows=[outcome],
        methodology_attribution={"records":[{"decision_id":"D-RESEARCH-1","methodology":"PRICE_ACTION"}]},
        error_taxonomy={"records":[{"decision_id":"D-RESEARCH-1","category":"UNCLASSIFIED"}]},
        current_decision_id="D-RESEARCH-1",
        market_decision={"decision_id":"D-RESEARCH-1","classification":"NO_TRADE","direction":"NEUTRAL"},
        scenarios={"candidates":[{"scenario_id":"S1","timeframe":"H1","direction":"BULLISH",
                                  "scenario_type":"CONTINUATION","trigger":{"field":"close","operator":"gt","value":1.1},
                                  "invalidation":{"field":"close","operator":"lt","value":1.0}}]},
        scenario_ranking={"ranked_candidates":[{"scenario_id":"S1","timeframe":"H1","direction":"BULLISH","ranking_score":65}]},
        lifecycle_by_scenario={"S1":{"status":"AWAITING_TRIGGER"}},
        evidence={"timeframes":[{"timeframe":"H1","status":"AVAILABLE","score":0.3,"available_at":"2026-11-28T11:59:00Z"}]},
        context={"timeframes":{"H1":{"latest_available_at":"2026-11-28T11:59:00Z"}},
                 "quality":{"H1":{"accepted":True,"warnings":[]}}},
        veto={"blockers":[]},
        freshness={"observations":[{"timeframe":"H1","status":"FRESH"}]},
        event_risk=event_risk,
        global_market_context={"status":"AVAILABLE","domains":{"rates":{"count":1,"stale_count":0,"freshness_unassessed_count":0}}},
        macro_context_status={"status":"AVAILABLE","node_count":3},
        gate_summary={"status":"REVIEW_ONLY_INCOMPLETE","blockers":["DATA_QUALITY"],"incomplete":["METHOD_CONTEXT"]},
    )
    expected={
        "scenario_alternative_comparison","scenario_duplicate_detection",
        "cross_timeframe_decision_consistency","decision_stability_monitor",
        "market_context_transitions","decision_veto_reason_rollup",
        "decision_traceability_index","decision_feedback_bridge",
        "decision_revision_history","abstention_review","event_overlap_analysis",
        "evidence_degradation_incidents","research_issue_prioritization",
        "research_feedback_packet",
    }
    assert expected.issubset(telemetry)
    assert telemetry["event_overlap_analysis"]["overlap_count"]==1
    assert telemetry["abstention_review"]["abstention_count"]==1
    assert telemetry["decision_feedback_bridge"]["linked"]==1
    assert telemetry["decision_traceability_index"]["sources"]["OHLC-H1"]
    assert telemetry["cross_timeframe_decision_consistency"]["state"]=="CONSISTENT"
    assert telemetry["research_feedback_packet"]["purpose"]=="RESEARCH_REVIEW_ONLY"
    assert telemetry["execution_authorized"] is False
    assert telemetry["order_submission_allowed"] is False
    assert telemetry["live_trading_enabled"] is False


def test_research_telemetry_does_not_infer_abstention_missed_profit(tmp_path):
    cutoff="2026-11-28T12:00:00Z"
    decision={"decision_id":"D-NO-TRADE","instrument":"EURUSD","decision_at":"2026-11-28T10:00:00Z",
              "information_cutoff":"2026-11-28T09:59:00Z","decision_type":"NO_TRADE",
              "direction":"NEUTRAL","regime":"RANGE","risk_assessment":{"status":"NOT_ASSESSED","reason_codes":[]},
              "admission_assessment":{},"evidence_refs":[]}
    outcome={"decision_id":"D-NO-TRADE","decision_as_of":"2026-11-28T10:00:00Z","as_of":"2026-11-28T10:00:00Z",
             "observed_at":"2026-11-28T11:00:00Z","status":"MATURE","horizon_bars":1,
             "classification":"NO_TRADE","direction":"NEUTRAL","alignment":None,
             "directional_change_pct":0.5}
    result=build_decision_research_telemetry(
        instrument="EURUSD",cutoff=cutoff,memory_root=tmp_path,
        historical_decisions=[decision],outcome_rows=[outcome],methodology_attribution={"records":[]},
        error_taxonomy={"records":[]},current_decision_id="D-NO-TRADE",
        market_decision={"decision_id":"D-NO-TRADE","classification":"NO_TRADE"},
        scenarios={"candidates":[]},scenario_ranking={"ranked_candidates":[]},lifecycle_by_scenario={},
        evidence={"timeframes":[]},context={"timeframes":{},"quality":{}},veto={},freshness={},
        event_risk={"status":"NOT_RUN","events":[],"excluded":[]},global_market_context={"domains":{}},
        macro_context_status={"status":"NOT_AVAILABLE"},gate_summary={"blockers":[],"incomplete":[]},
    )
    abstention=result["abstention_review"]["records"][0]
    assert abstention["outcome_directional_change_pct"]==0.5
    assert abstention["review_label"]=="UNREVIEWED"
    assert "missed_profit" not in abstention
    assert result["execution_authorized"] is False
