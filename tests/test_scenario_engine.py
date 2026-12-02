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



def mtf_node(node_id, timeframe, payload, collection="structure_events"):
    return {
        "node_id": node_id,
        "instrument": "XAUUSD",
        "timeframe": timeframe,
        "source_collection": collection,
        "available_at": "2026-11-24T09:45:00+00:00",
        "payload": payload,
    }


def mtf_graph(nodes, timeframes=("D1", "M15"), coverage=None):
    if coverage is None:
        coverage = {}
        for timeframe in timeframes:
            count = sum(node.get("timeframe") == timeframe for node in nodes)
            coverage[timeframe] = {"structure_events": {"eligible_rows": count, "included_nodes": count}}
    return {
        "instrument": "XAUUSD",
        "timeframe": "MULTI",
        "timeframes": list(timeframes),
        "as_of": "2026-11-24T10:00:00+00:00",
        "source_coverage_by_timeframe": coverage,
        "nodes": nodes,
    }


def mtf_scenario(**overrides):
    definition = {
        "scenario_id": "XAU_MTF_BULLISH_CONTINUATION",
        "title": "Higher-timeframe context with operational confirmation",
        "hypothesis": "BULLISH",
        "timeframe": "MULTI",
        "timeframes": ["D1", "M15"],
        "horizon_minutes": 1440,
        "required_sources": [
            {"source_collection": "structure_events", "timeframe": "D1"},
            {"source_collection": "structure_events", "timeframe": "M15"},
        ],
        "triggers": [
            {
                "source_collection": "structure_events",
                "timeframe": "D1",
                "field": "payload.resulting_trend",
                "operator": "eq",
                "value": "BULLISH",
            },
            {
                "source_collection": "structure_events",
                "timeframe": "M15",
                "field": "payload.event_class",
                "operator": "eq",
                "value": "BULLISH_BREAK",
            },
        ],
        "invalidations": [],
    }
    definition.update(overrides)
    return definition


def test_multi_timeframe_scenario_requires_all_explicit_timeframe_conditions():
    evidence = mtf_graph([
        mtf_node("daily-context", "D1", {"resulting_trend": "BULLISH"}),
        mtf_node("intraday-break", "M15", {"event_class": "BULLISH_BREAK"}),
    ], coverage={
        "D1": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
        "M15": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
    })

    result = evaluate_scenarios(evidence, [mtf_scenario()])[0]

    assert result["status"] == "ACTIVE"
    assert result["timeframe"] == "MULTI"
    assert result["timeframes"] == ["D1", "M15"]
    assert [item["timeframe"] for item in result["trigger_evaluations"]] == ["D1", "M15"]


def test_multi_timeframe_scenario_does_not_match_evidence_from_another_timeframe():
    evidence = mtf_graph([
        mtf_node("daily-bearish", "D1", {"resulting_trend": "BEARISH"}),
        mtf_node("intraday-break", "M15", {"event_class": "BULLISH_BREAK"}),
    ], coverage={
        "D1": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
        "M15": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
    })

    result = evaluate_scenarios(evidence, [mtf_scenario()])[0]

    assert result["status"] == "WATCH"
    assert result["trigger_evaluations"][0]["matched"] is False
    assert result["trigger_evaluations"][1]["matched"] is True
    assert result["trigger_evaluations"][0]["matched_node_ids"] == []


def test_multi_timeframe_scenario_fails_closed_when_a_required_timeframe_is_missing():
    evidence = mtf_graph([
        mtf_node("intraday-break", "M15", {"event_class": "BULLISH_BREAK"}),
    ], timeframes=("M15",), coverage={
        "M15": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
    })

    result = evaluate_scenarios(evidence, [mtf_scenario()])[0]

    assert result["status"] == "INSUFFICIENT_DATA"
    assert result["coverage"]["missing_timeframes"] == ["D1"]


def test_multi_timeframe_scenario_fails_closed_when_source_is_missing_on_one_timeframe():
    evidence = mtf_graph([
        mtf_node("intraday-break", "M15", {"event_class": "BULLISH_BREAK"}),
    ], coverage={
        "D1": {},
        "M15": {"structure_events": {"eligible_rows": 1, "included_nodes": 1}},
    })

    result = evaluate_scenarios(evidence, [mtf_scenario()])[0]

    assert result["status"] == "INSUFFICIENT_DATA"
    assert result["coverage"]["missing_sources"] == [
        {"source_collection": "structure_events", "timeframe": "D1"}
    ]


def test_multi_timeframe_scenario_requires_timeframe_on_each_condition():
    configured = mtf_scenario()
    del configured["triggers"][0]["timeframe"]

    with pytest.raises(ValueError, match="require an explicit timeframe"):
        evaluate_scenarios(mtf_graph([]), [configured])


def test_multi_timeframe_scenario_normalizes_timeframes_without_mutating_config():
    configured = mtf_scenario(
        timeframes=[" d1 ", "m15"],
        required_sources=[
            {"source_collection": "structure_events", "timeframe": " d1 "},
            {"source_collection": "structure_events", "timeframe": "m15"},
        ],
        triggers=[
            {
                "source_collection": "structure_events", "timeframe": " d1 ",
                "field": "payload.resulting_trend", "operator": "eq", "value": "BULLISH",
            },
            {
                "source_collection": "structure_events", "timeframe": "m15",
                "field": "payload.event_class", "operator": "eq", "value": "BULLISH_BREAK",
            },
        ],
    )
    original_timeframe = configured["triggers"][0]["timeframe"]

    result = evaluate_scenarios(mtf_graph([
        mtf_node("daily-context", "D1", {"resulting_trend": "BULLISH"}),
        mtf_node("intraday-break", "M15", {"event_class": "BULLISH_BREAK"}),
    ]), [configured])[0]

    assert result["status"] == "ACTIVE"
    assert configured["triggers"][0]["timeframe"] == original_timeframe == " d1 "



def test_multi_timeframe_scenario_rejects_inconsistent_coverage_keys():
    evidence = mtf_graph(
        [],
        timeframes=("D1", "M15"),
        coverage={"D1": {"structure_events": {"eligible_rows": 0, "included_nodes": 0}}},
    )

    with pytest.raises(ValueError, match="coverage keys do not match"):
        evaluate_scenarios(evidence, [mtf_scenario()])


def test_scenario_condition_matches_normalized_node_timeframe():
    evidence = graph([
        node("break", "structure_events", {"event_class": "BULLISH_BREAK"})
    ])
    evidence["nodes"][0]["timeframe"] = " m15 "
    configured = scenario(triggers=[{
        "source_collection": "structure_events", "timeframe": "M15",
        "field": "payload.event_class", "operator": "eq", "value": "BULLISH_BREAK",
    }])
    result = evaluate_scenarios(evidence, [configured])[0]
    assert result["status"] == "ACTIVE"
    assert result["trigger_evaluations"][0]["matched_node_ids"] == ["break"]

import pytest
from market_intelligence.scenario_engine import build_scenario_set, validate_scenario

ASOF="2026-11-26T10:00:00Z"

def candidate(sid="s1",direction="BULLISH",expiry="2026-11-26T12:00:00Z"):
    return {"scenario_id":sid,"instrument":"XAUUSD","hypothesis":direction,"statement":"Conditional hypothesis; no forecast probability asserted","created_at":ASOF,"expires_at":expiry,"trigger":{"price_condition":"provided by analyst"},"invalidation":{"price_condition":"provided by analyst"},"evidence_refs":[{"evidence_id":"e1","available_at":"2026-11-26T09:30:00Z"}],"limitations":["Not a trade recommendation"]}

def test_valid_scenario_set_preserves_competing_hypotheses_and_hashes():
    result=build_scenario_set([candidate("bull","BULLISH"),candidate("bear","BEARISH")],instrument="XAUUSD",as_of=ASOF)
    assert result["scenario_count"]==2
    assert result["alternatives_present"]
    assert result["execution_authorized"] is False
    assert all(s["content_hash"] for s in result["scenarios"])

def test_scenario_rejects_future_evidence():
    item=candidate()
    item["evidence_refs"]=[{"evidence_id":"future","available_at":"2026-11-26T10:01:00Z"}]
    with pytest.raises(ValueError,match="unavailable"):
        validate_scenario(item,as_of=ASOF)

def test_scenario_requires_expiry_and_explicit_conditions():
    item=candidate()
    item["expires_at"]=ASOF
    with pytest.raises(ValueError,match="expires_at"):
        validate_scenario(item,as_of=ASOF)
    item=candidate()
    item["trigger"]={}
    with pytest.raises(ValueError,match="trigger"):
        validate_scenario(item,as_of=ASOF)

def test_scenario_set_rejects_duplicate_ids_and_wrong_instrument():
    with pytest.raises(ValueError,match="Duplicate"):
        build_scenario_set([candidate(),candidate()],instrument="XAUUSD",as_of=ASOF)
    item=candidate()
    item["instrument"]="NAS100"
    with pytest.raises(ValueError,match="instrument mismatch"):
        build_scenario_set([item],instrument="XAUUSD",as_of=ASOF)

def test_scenario_creation_after_cutoff_rejected():
    item=candidate()
    item["created_at"]="2026-11-26T10:01:00Z"
    with pytest.raises(ValueError,match="after cutoff"):
        validate_scenario(item,as_of=ASOF)

def test_scenario_evaluator_rejects_duplicate_node_ids():
    nodes=[node("same","structure_events",{"event_class":"BULLISH_BREAK"}),node("same","structure_events",{"event_class":"RANGE"})]
    with pytest.raises(ValueError,match="duplicate"):
        evaluate_scenarios(graph(nodes),[scenario()])

def test_scenario_evaluator_never_matches_future_evidence():
    future=node("later","structure_events",{"event_class":"BULLISH_BREAK"},available_at="2026-11-24T10:15:00+00:00")
    with pytest.raises(ValueError,match="future evidence"):
        evaluate_scenarios(graph([future]),[scenario()])

def test_scenario_evaluator_reports_instrument_filtered_evidence_as_waiting():
    evidence=graph([node("foreign","structure_events",{"event_class":"BULLISH_BREAK"})])
    evidence["nodes"][0]["instrument"]="EURUSD"
    result=evaluate_scenarios(evidence,[scenario()])[0]
    assert result["status"]=="WAITING"
    assert result["trigger_evaluations"][0]["matched_node_ids"]==[]

def test_scenario_evaluator_contains_operator():
    configured=scenario(triggers=[{"source_collection":"structure_events","field":"payload.tags","operator":"contains","value":"break"}])
    evidence=graph([node("tagged","structure_events",{"tags":["break","trend"]})])
    assert evaluate_scenarios(evidence,[configured])[0]["status"]=="ACTIVE"


def test_single_timeframe_rule_does_not_match_other_timeframe_nodes():
    evidence=graph([node("wrong-tf","structure_events",{"event_class":"BULLISH_BREAK"})])
    evidence["nodes"][0]["timeframe"]="H1"
    configured=scenario(triggers=[{"source_collection":"structure_events","field":"payload.event_class","operator":"eq","value":"BULLISH_BREAK"}])
    result=evaluate_scenarios(evidence,[configured])[0]
    assert result["status"]=="WAITING"
    assert result["trigger_evaluations"][0]["matched_node_ids"]==[]


def test_scenario_condition_does_not_match_missing_field_as_null():
    evidence=graph([node("empty","structure_events",{})])
    configured=scenario(triggers=[{"source_collection":"structure_events","field":"payload.absent","operator":"eq","value":None}])
    result=evaluate_scenarios(evidence,[configured])[0]
    assert result["status"]=="WAITING"
    assert result["trigger_evaluations"][0]["matched_node_ids"]==[]


def test_single_timeframe_graph_defaults_nodes_without_timeframe_to_graph_tf():
    evidence=graph([node("implicit","structure_events",{"event_class":"BULLISH_BREAK"})])
    configured=scenario(triggers=[{"source_collection":"structure_events","field":"payload.event_class","operator":"eq","value":"BULLISH_BREAK"}])
    result=evaluate_scenarios(evidence,[configured])[0]
    assert result["status"]=="ACTIVE"
    assert result["trigger_evaluations"][0]["matched_node_ids"]==["implicit"]


def test_single_timeframe_rejects_explicit_rule_timeframe_mismatch():
    configured=scenario(triggers=[{"source_collection":"structure_events","timeframe":"H1","field":"payload.event_class","operator":"eq","value":"BULLISH_BREAK"}])
    with pytest.raises(ValueError,match="condition timeframe mismatch"):
        evaluate_scenarios(graph([]),[configured])


def test_single_timeframe_rejects_required_source_timeframe_mismatch():
    configured=scenario(required_sources=[{"source_collection":"structure_events","timeframe":"H1"}])
    with pytest.raises(ValueError,match="required source timeframe mismatch"):
        evaluate_scenarios(graph([]),[configured])

def test_duplicate_graph_timeframe_declaration_rejected():
    evidence=graph([])
    evidence["timeframes"]=["M15","M15"]
    with pytest.raises(ValueError,match="duplicate evidence graph timeframes"):
        evaluate_scenarios(evidence,[])

def test_duplicate_scenario_ids_rejected():
    evidence=graph([node("break","structure_events",{"event_class":"BULLISH_BREAK"})])
    import pytest
    with pytest.raises(ValueError,match="duplicate scenario_id"):
        evaluate_scenarios(evidence,[scenario(),scenario()])
