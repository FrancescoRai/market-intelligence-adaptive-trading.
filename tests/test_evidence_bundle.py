import pytest

from market_intelligence.evidence_bundle import build_directional_evidence_bundles


def graph(nodes, source_coverage=None):
    return {
        "schema_version": "evidence-graph/0.2.0",
        "instrument": "XAUUSD",
        "timeframe": "M15",
        "as_of": "2026-11-24T10:00:00+00:00",
        "source_coverage": source_coverage or {},
        "nodes": nodes,
    }


def node(node_id, direction=None, source="fvg_events", available_at="2026-11-24T09:45:00+00:00"):
    payload = {"evidence_direction": direction} if direction is not None else {}
    return {
        "node_id": node_id,
        "node_type": "OBSERVATION",
        "source_collection": source,
        "source_identity": node_id,
        "event_time": available_at,
        "available_at": available_at,
        "epistemic_class": "OBSERVATION",
        "source": "TEST",
        "detector_version": "1",
        "payload": payload,
    }


def test_bundles_separate_explicit_support_and_contrary_evidence():
    bundles = build_directional_evidence_bundles(
        graph(
            [node("bull", "BULLISH"), node("bear", "BEARISH"), node("unknown")],
            {"fvg_events": {"input_rows": 3, "included_nodes": 3}},
        )
    )
    bullish, bearish = bundles

    assert bullish["hypothesis"] == "BULLISH"
    assert [item["node_id"] for item in bullish["evidence"]["supporting"]] == ["bull"]
    assert [item["node_id"] for item in bullish["evidence"]["contrary"]] == ["bear"]
    assert [item["node_id"] for item in bullish["evidence"]["unclassified"]] == ["unknown"]
    assert [item["node_id"] for item in bearish["evidence"]["supporting"]] == ["bear"]
    assert [item["node_id"] for item in bearish["evidence"]["contrary"]] == ["bull"]
    assert bullish["assessment"]["score"] is None
    assert bullish["assessment"]["probability"] is None


def test_bundle_does_not_infer_direction_from_event_or_node_type_or_geometry():
    evidence = node("choch")
    evidence["node_type"] = "BEARISH_CHOCH"
    evidence["payload"] = {"direction": "BEARISH"}
    bundles = build_directional_evidence_bundles(graph([evidence]))
    assert bundles[0]["counts"]["unclassified"] == 1
    assert bundles[1]["counts"]["unclassified"] == 1


def test_bundle_keeps_empty_but_available_sources_distinct_from_missing_sources():
    bundles = build_directional_evidence_bundles(
        graph(
            [node("one")],
            {
                "fvg_events": {"input_rows": 1, "included_nodes": 1},
                "macro_events": {"input_rows": 0, "included_nodes": 0},
            },
        ),
        required_sources=("fvg_events", "macro_events", "news_events"),
    )
    coverage = bundles[0]["coverage"]
    assert "macro_events" in coverage["present_sources"]
    assert "news_events" in coverage["missing_sources"]
    assert bundles[0]["status"] == "PARTIAL_COVERAGE"


def test_bundle_rejects_future_available_evidence():
    future = node("future", "BULLISH", available_at="2026-11-24T10:15:00+00:00")
    with pytest.raises(ValueError, match="later than its as_of"):
        build_directional_evidence_bundles(graph([future]))


def test_bundle_ids_are_deterministic():
    evidence = graph([node("one", "BULLISH")])
    first = build_directional_evidence_bundles(evidence)
    second = build_directional_evidence_bundles(evidence)
    assert [item["bundle_id"] for item in first] == [item["bundle_id"] for item in second]

def test_bundle_rejects_naive_cutoff():
    evidence=graph([node("one","BULLISH")])
    evidence["as_of"]="2026-11-24T10:00:00"
    with pytest.raises(ValueError,match="as_of must be timezone-aware"):
        build_directional_evidence_bundles(evidence)

def test_bundle_rejects_naive_available_at():
    evidence=node("one","BULLISH",available_at="2026-11-24T09:45:00")
    with pytest.raises(ValueError,match="available_at must be timezone-aware"):
        build_directional_evidence_bundles(graph([evidence]))
