from market_intelligence.market_briefing import build_market_briefing


def _context():
    return {
        "instrument": "XAUUSD", "as_of": "2026-11-25T12:00:00Z",
        "alignment": "CONFLICTING_TIMEFRAME_EVIDENCE",
        "timeframes": {
            "H1": {"status": "AVAILABLE", "structure_direction": "BULLISH",
                   "direction_status": "AVAILABLE", "regime": "TREND"},
            "M15": {"status": "AVAILABLE", "structure_direction": "BEARISH",
                    "direction_status": "AVAILABLE", "regime": "TRANSITION"},
            "M5": {"status": "INSUFFICIENT_DATA", "reason": "No closed bar"},
        },
        "historical_context": {"timeframes": {"H1": {"status": "AVAILABLE",
                                                       "closed_bar_count": 100}}},
        "evidence_graph": {"node_count": 7, "edge_count": 3},
        "scenarios": [{"scenario_id": "s1", "status": "WATCH"}],
        "scenario_evaluation_status": "CONFIGURED",
        "methodology_assessments": [{"rule_id": "r1", "applicability": "INSUFFICIENT_DATA"}],
        "methodology_evaluation_status": "CONFIGURED",
        "missing_timeframes": ["M5"],
        "missing_evidence_graph_timeframes": ["M5"],
    }


def test_briefing_preserves_conflicts_and_missing_coverage():
    result = build_market_briefing(_context())
    assert result["status"] == "AVAILABLE"
    assert result["structure"]["alignment"] == "CONFLICTING_TIMEFRAME_EVIDENCE"
    assert result["coverage"]["unavailable_timeframes"][0]["timeframe"] == "M5"
    assert result["structure"]["timeframe_directions"] == [
        {"timeframe": "H1", "direction": "BULLISH", "direction_status": "AVAILABLE"},
        {"timeframe": "M15", "direction": "BEARISH", "direction_status": "AVAILABLE"},
    ]
    assert result["scenarios"]["items"][0]["status"] == "WATCH"


def test_briefing_fails_closed_without_identity():
    context = _context()
    del context["instrument"]
    try:
        build_market_briefing(context)
    except ValueError:
        return
    raise AssertionError("instrument must be required")


def test_briefing_marks_conflicting_partial_context_for_review():
    result = build_market_briefing(_context())
    assert result["context_completeness"] == "CONTEXT_REQUIRES_REVIEW"
    assert {item["id"] for item in result["review_gates"]} == {
        "TIMEFRAME_COVERAGE", "EVIDENCE_GRAPH_COVERAGE", "STRUCTURAL_ALIGNMENT", "TIMEFRAME_DIRECTION_CONFLICT", "SCENARIOS", "SCENARIO_PORTFOLIO", "METHODOLOGIES"
    }

def test_briefing_embeds_scenario_portfolio_review():
    context = _context()
    context['scenarios'] = [
        {'scenario_id': 'bull', 'status': 'ACTIVE', 'trigger_evaluations': [{'matched': True}]},
        {'scenario_id': 'bear', 'status': 'ACTIVE', 'trigger_evaluations': [{'matched': True}]},
    ]
    result = build_market_briefing(context)
    review = result['scenarios']['portfolio_review']
    assert review['active_scenario_conflict'] is True
    assert review['status_counts']['ACTIVE'] == 2

def test_briefing_review_gate_blocks_multiple_active_scenarios():
    context = _context()
    context['scenarios'] = [
        {'scenario_id': 'a', 'status': 'ACTIVE', 'trigger_evaluations': [{'matched': True}]},
        {'scenario_id': 'b', 'status': 'ACTIVE', 'trigger_evaluations': [{'matched': True}]},
    ]
    result = build_market_briefing(context)
    gate = next(item for item in result['review_gates'] if item['id'] == 'SCENARIO_PORTFOLIO')
    assert gate['status'] == 'REVIEW_REQUIRED'
    assert gate['active_conflict'] is True
    assert result['context_completeness'] == 'CONTEXT_REQUIRES_REVIEW'

def test_briefing_counts_conflicting_timeframe_directions_without_vote():
    result = build_market_briefing(_context())
    counts = result['structure']['direction_counts']
    assert counts['BULLISH'] == 1
    assert counts['BEARISH'] == 1
    assert result['structure']['conflicting_directional_timeframes'] is True

def test_briefing_completeness_requires_review_when_timeframes_conflict():
    result = build_market_briefing(_context())
    gate = next(item for item in result['review_gates'] if item['id'] == 'TIMEFRAME_DIRECTION_CONFLICT')
    assert gate['status'] == 'REVIEW_REQUIRED'
    assert result['context_completeness'] == 'CONTEXT_REQUIRES_REVIEW'
