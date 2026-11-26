from market_intelligence.market_review import build_market_review


def _inputs():
    cutoff = "2026-11-26T12:00:00Z"
    graph = {
        "instrument": "XAUUSD", "timeframe": "M15", "as_of": cutoff,
        "source_coverage": {"structure": {"included_nodes": 1}},
        "nodes": [{
            "node_id": "n1", "source_collection": "structure",
            "available_at": cutoff, "timeframe": "M15",
            "payload": {"state": "confirmed"},
        }],
    }
    scenarios = [{
        "scenario_id": "s1", "title": "Configured structure scenario",
        "hypothesis": "BULLISH", "timeframe": "M15", "horizon_minutes": 60,
        "required_sources": ["structure"],
        "triggers": [{"source_collection": "structure", "field": "payload.state",
                      "operator": "eq", "value": "confirmed"}],
        "invalidations": [],
    }]
    context = {
        "instrument": "XAUUSD", "as_of": cutoff,
        "timeframes": {"M15": {"status": "AVAILABLE",
            "structure_direction": "BULLISH", "direction_status": "AVAILABLE",
            "regime": "TREND"}},
        "alignment": "CONSISTENT_DIRECTIONAL_EVIDENCE",
        "missing_timeframes": [], "missing_evidence_graph_timeframes": [],
        "methodology_assessments": [],
        "methodology_evaluation_status": "CONFIGURED",
    }
    return graph, scenarios, context


def test_composition_integrates_scenario_briefing_and_assessment():
    graph, definitions, context = _inputs()
    report = build_market_review(graph, definitions, context)
    assert report["scenarios"][0]["status"] == "ACTIVE"
    assert len(report["evidence_bundles"]) == 2
    assert report["briefing"]["instrument"] == "XAUUSD"
    assert report["decision_assessment"]["risk_review"] == "NOT_PERFORMED"
    assert report["execution"] == "NOT_REQUESTED"
    # The test scenario intentionally lacks explicit invalidation criteria and must not pass risk-review readiness.
    assert report["decision_assessment"]["classification"] == "ASSESSMENT_BLOCKED"
    assert any("invalidation" in reason.lower() for reason in report["decision_assessment"]["reasons"])
    assert report["review_id"].startswith("mr_")


def test_future_evidence_blocks_review_at_composition_boundary():
    graph, definitions, context = _inputs()
    graph["nodes"][0]["available_at"] = "2026-11-26T12:01:00Z"
    report = build_market_review(graph, definitions, context)
    coverage = report["coverage_integrity"]
    assert coverage["status"] == "BLOCKED"
    assert "POST_CUTOFF_EVIDENCE" in coverage["flags"]
    assert report["decision_assessment"]["classification"] == "ASSESSMENT_BLOCKED"


def test_explicit_invalidation_allows_risk_review_assessment_when_gates_pass():
    graph, definitions, context = _inputs()
    definitions[0]["invalidations"] = [{
        "source_collection": "structure", "field": "payload.state",
        "operator": "eq", "value": "invalidated",
    }]
    report = build_market_review(graph, definitions, context)
    assert report["scenarios"][0]["status"] == "ACTIVE"
    assert report["decision_assessment"]["classification"] == "ASSESSMENT_READY_FOR_RISK_REVIEW"
    assert report["risk_review"] == "NOT_PERFORMED"
    assert report["execution"] == "NOT_REQUESTED"


def test_review_reports_coverage_counts_and_missing_timeframes():
    graph, definitions, context = _inputs()
    context["missing_timeframes"] = ["H4"]
    context["missing_evidence_graph_timeframes"] = ["H4"]
    coverage = build_market_review(graph, definitions, context)["coverage_integrity"]
    assert coverage["node_count"] == 1
    assert coverage["collection_counts"] == {"structure": 1}
    assert coverage["timeframe_counts"] == {"M15": 1}
    assert coverage["status"] == "REQUIRES_REVIEW"
    assert "MISSING_FEATURE_TIMEFRAMES" in coverage["flags"]


def test_review_coverage_flags_duplicate_and_future_evidence():
    graph, definitions, context = _inputs()
    graph["nodes"].append(dict(graph["nodes"][0]))
    graph["nodes"][1]["available_at"] = "2026-11-26T12:01:00Z"
    coverage = build_market_review(graph, definitions, context)["coverage_integrity"]
    assert coverage["status"] == "BLOCKED"
    assert "DUPLICATE_NODE_IDS" in coverage["flags"]
    assert "POST_CUTOFF_EVIDENCE" in coverage["flags"]


def test_coverage_integrity_gate_blocks_assessment_readiness():
    graph, definitions, context = _inputs()
    context["missing_timeframes"] = ["H4"]
    context["missing_evidence_graph_timeframes"] = ["H4"]
    report = build_market_review(graph, definitions, context)
    assert report["coverage_integrity"]["status"] == "REQUIRES_REVIEW"
    assert report["decision_assessment"]["classification"] == "ASSESSMENT_BLOCKED"
    assert any("EVIDENCE_INTEGRITY" in reason for reason in report["decision_assessment"]["reasons"])


def test_review_blocks_malformed_missing_timeframe_metadata():
    graph, definitions, context = _inputs()
    context["missing_timeframes"] = "H4"
    report = build_market_review(graph, definitions, context)
    coverage = report["coverage_integrity"]
    assert coverage["status"] == "BLOCKED"
    assert "INVALID_COVERAGE_METADATA" in coverage["flags"]


def test_malformed_graph_missing_timeframe_metadata_blocks_review():
    graph, definitions, context = _inputs()
    context["missing_evidence_graph_timeframes"] = {"H4": "missing"}
    report = build_market_review(graph, definitions, context)
    coverage = report["coverage_integrity"]
    assert coverage["status"] == "BLOCKED"
    assert "INVALID_COVERAGE_METADATA" in coverage["flags"]
    assert report["decision_assessment"]["classification"] == "ASSESSMENT_BLOCKED"


def test_review_optional_hypothesis_comparison_is_integrated_and_fingerprinted():
    graph, definitions, context = _inputs()
    hypotheses = [{"hypothesis_id": "bullish_structure", "statement": "Structure supports continuation", "predicates": [
        {"source_collection": "structure", "field": "state", "operator": "eq", "value": "confirmed", "role": "SUPPORTS", "timeframe": "M15"},
        {"source_collection": "missing_source", "field": "state", "operator": "eq", "value": "confirmed", "role": "CONTRADICTS", "timeframe": "M15"}] }]
    report = build_market_review(graph, definitions, context, hypothesis_definitions=hypotheses)
    assert report["hypothesis_reasoning"] is not None
    assert report["hypothesis_reasoning"]["hypotheses"][0]["status"] == "PARTIAL_SUPPORT"
    assert report["execution"] == "NOT_REQUESTED"
    plain = build_market_review(graph, definitions, context)
    assert plain["hypothesis_reasoning"] is None
    assert plain["input_fingerprint"] != report["input_fingerprint"]
