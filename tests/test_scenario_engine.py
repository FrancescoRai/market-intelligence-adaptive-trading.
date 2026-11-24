import pytest

from market_intelligence.scenario_engine import evaluate_scenarios


def graph(nodes, sources=None):
    return {
        "instrument": "XAUUSD",
        "timeframe": "M15",
        "as_of": "2026-11-24T10:00:00+00:00",
        "source_coverage": sources if sources is not None else {
            collection: {"eligible_rows": sum(node.get("source_collection") == collection for node in nodes)}
            for collection in {node.get("source_collection") for node in nodes}
        },
        "nodes": nodes,
    }


def node(node_id, collection, payload, available_at="2026-11-24T09:45:00+00:00"):
    return {
        "node_id": node_id,
        "source_collection": collection,
        "available_at": available_at,
        "payload": payload,
    }


def scenario(**overrides):
    definition = {
        "scenario_id": "XAU_BULLISH_BREAKOUT",
        "title": "Bullish structure break",
        "hypothesis": "BULLISH",
        "timeframe": "M15",
        "horizon_minutes": 240,
        "required_sources": ["structure_events"],
        "triggers": [{
            "source_collection": "structure_events",
            "field": "payload.event_class",
            "operator": "eq",
            "value": "BULLISH_BREAK",
        }],
        "invalidations": [{
            "source_collection": "structure_events",
            "field": "payload.event_class",
            "operator": "eq",
            "value": "BEARISH_BREAK",
        }],
    }
    definition.update(overrides)
    return definition


def test_scenario_becomes_active_only_when_all_configured_triggers_match():
    evidence = graph([
        node("break", "structure_events", {"event_class": "BULLISH_BREAK"})
    ])
    result = evaluate_scenarios(evidence, [scenario()])[0]
    assert result["status"] == "ACTIVE"
    assert result["trigger_evaluations"][0]["matched_node_ids"] == ["break"]
    assert result["hypothesis"] == "BULLISH"


def test_scenario_waits_when_no_trigger_matches():
    evidence = graph([
        node("other", "structure_events", {"event_class": "RANGE"})
    ])
    result = evaluate_scenarios(evidence, [scenario()])[0]
    assert result["status"] == "WAITING"


def test_scenario_is_invalidated_by_explicit_invalidation_condition():
    evidence = graph([
        node("break", "structure_events", {"event_class": "BULLISH_BREAK"}),
        node("invalid", "structure_events", {"event_class": "BEARISH_BREAK"}),
    ])
    result = evaluate_scenarios(evidence, [scenario()])[0]
    assert result["status"] == "INVALIDATED"
    assert result["invalidation_evaluations"][0]["matched_node_ids"] == ["invalid"]


def test_scenario_reports_partial_trigger_state_as_watch():
    evidence = graph([
        node("first", "structure_events", {"event_class": "BULLISH_BREAK"}),
        node("second", "other_collection", {"event_class": "CONFIRMATION"}),
    ])
    configured = scenario(triggers=[
        {"source_collection": "structure_events", "field": "payload.event_class", "operator": "eq", "value": "BULLISH_BREAK"},
        {"source_collection": "other_collection", "field": "payload.event_class", "operator": "eq", "value": "CONFIRMATION"},
        {"source_collection": "other_collection", "field": "payload.event_class", "operator": "eq", "value": "SECOND_CONFIRMATION"},
    ])
    result = evaluate_scenarios(evidence, [configured])[0]
    assert result["status"] == "WATCH"


def test_scenario_fails_closed_when_required_source_is_missing():
    evidence = graph([], sources={})
    result = evaluate_scenarios(evidence, [scenario()])[0]
    assert result["status"] == "INSUFFICIENT_DATA"
    assert result["coverage"]["missing_sources"] == ["structure_events"]


def test_scenario_rejects_future_evidence_and_invalid_rules():
    future = node("future", "structure_events", {"event_class": "BULLISH_BREAK"},
                  available_at="2026-11-24T10:15:00+00:00")
    with pytest.raises(ValueError):
        evaluate_scenarios(graph([future]), [scenario()])
    invalid = scenario(triggers=[{"source_collection": "structure_events", "field": "payload.x", "operator": "eval", "value": 1}])
    with pytest.raises(ValueError, match="unsupported operator"):
        evaluate_scenarios(graph([]), [invalid])
