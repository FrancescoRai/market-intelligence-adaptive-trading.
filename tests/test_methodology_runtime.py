import pytest

from market_intelligence.methodology import MethodologyRule
from market_intelligence.methodology_runtime import (
    MethodologyPredicate,
    MethodologyRuntimeRule,
    evaluate_methodology_rules,
)


def rule(status="FORMALIZED"):
    return MethodologyRuntimeRule(
        rule=MethodologyRule(
            rule_id="wyckoff-range-break",
            methodology_id="WYCKOFF",
            name="Source-backed range break condition",
            prerequisites=("completed_range",),
            conditions=("close_above_range_high",),
            invalidation_conditions=("close_back_inside_range",),
            evidence_ids=("doc-1:p12",),
            status=status,
        ),
        predicates=(
            MethodologyPredicate(
                source_collection="market_structure",
                field="resulting_trend",
                operator="eq",
                value="BULLISH",
                role="SUPPORTS",
                timeframe="H1",
            ),
        ),
        supported_timeframes=("H1",),
        supported_instruments=("XAUUSD",),
        source_variant="source-author-a-v1",
    )


def graph(nodes):
    return {
        "as_of": "2026-01-01T12:00:00Z",
        "timeframe": "H1",
        "nodes": nodes,
    }


def bullish_node():
    return {
        "node_id": "event-1",
        "source_collection": "market_structure",
        "timeframe": "H1",
        "available_at": "2026-01-01T11:00:00Z",
        "resulting_trend": "BULLISH",
    }


def test_source_backed_formalized_rule_is_applicable_when_predicate_matches():
    result = evaluate_methodology_rules(
        graph([bullish_node()]), [rule()], instrument="XAUUSD", timeframe="H1"
    )
    assessment = result["assessments"][0]
    assert result["schema_version"] == "methodology-runtime-assessment/0.1.0"
    assert assessment["applicability"] == "APPLICABLE"
    assert assessment["supporting_evidence_ids"] == ["event-1"]
    assert assessment["rule_source_evidence_ids"] == ["doc-1:p12"]
    assert assessment["empirical_validation_status"] == "NOT_VALIDATED"


def test_missing_market_evidence_is_insufficient_not_negative():
    result = evaluate_methodology_rules(
        graph([]), [rule()], instrument="XAUUSD", timeframe="H1"
    )
    assessment = result["assessments"][0]
    assert assessment["applicability"] == "INSUFFICIENT_DATA"
    assert assessment["missing_inputs"] == ["market_structure:resulting_trend@H1"]


def test_source_only_rule_cannot_become_applicable():
    result = evaluate_methodology_rules(
        graph([bullish_node()]), [rule(status="SOURCE_ONLY")],
        instrument="XAUUSD", timeframe="H1",
    )
    assert result["assessments"][0]["applicability"] == "UNVALIDATED"


def test_unsupported_instrument_is_not_applicable():
    result = evaluate_methodology_rules(
        graph([bullish_node()]), [rule()], instrument="NAS100", timeframe="H1"
    )
    assert result["assessments"][0]["applicability"] == "NOT_APPLICABLE"


def test_future_evidence_is_rejected():
    node = bullish_node()
    node["available_at"] = "2026-01-01T12:00:01Z"
    with pytest.raises(ValueError, match="future evidence"):
        evaluate_methodology_rules(
            graph([node]), [rule()], instrument="XAUUSD", timeframe="H1"
        )


def test_counter_evidence_is_preserved_as_partial_applicability():
    runtime_rule = rule()
    runtime_rule = MethodologyRuntimeRule(
        rule=runtime_rule.rule,
        predicates=runtime_rule.predicates + (
            MethodologyPredicate(
                source_collection="market_response",
                field="acceptance",
                operator="eq",
                value="FAILED",
                role="CONTRADICTS",
                timeframe="H1",
            ),
        ),
        supported_timeframes=runtime_rule.supported_timeframes,
        supported_instruments=runtime_rule.supported_instruments,
        source_variant=runtime_rule.source_variant,
    )
    counter = {
        "node_id": "response-1",
        "source_collection": "market_response",
        "timeframe": "H1",
        "available_at": "2026-01-01T11:30:00Z",
        "acceptance": "FAILED",
    }
    result = evaluate_methodology_rules(
        graph([bullish_node(), counter]), [runtime_rule],
        instrument="XAUUSD", timeframe="H1",
    )
    assessment = result["assessments"][0]
    assert assessment["applicability"] == "PARTIALLY_APPLICABLE"
    assert assessment["contradicting_evidence_ids"] == ["response-1"]



def test_multi_timeframe_methodology_rule_requires_each_declared_timeframe():
    base = rule()
    combined = MethodologyRuntimeRule(
        rule=base.rule,
        predicates=base.predicates + (
            MethodologyPredicate(
                source_collection="market_structure",
                field="resulting_trend",
                operator="eq",
                value="BULLISH",
                role="SUPPORTS",
                timeframe="M15",
            ),
        ),
        supported_timeframes=("H1", "M15"),
        supported_instruments=("XAUUSD",),
        source_variant="source-author-a-v1",
    )
    nodes = [
        bullish_node(),
        {
            "node_id": "event-m15",
            "source_collection": "market_structure",
            "timeframe": "M15",
            "available_at": "2026-01-01T11:45:00Z",
            "resulting_trend": "BULLISH",
        },
    ]
    mtf_graph = {
        "as_of": "2026-01-01T12:00:00Z",
        "timeframe": "MULTI",
        "timeframes": ["H1", "M15"],
        "nodes": nodes,
    }
    full = evaluate_methodology_rules(
        mtf_graph, [combined], instrument="XAUUSD", timeframe="MULTI"
    )
    assert full["assessments"][0]["applicability"] == "APPLICABLE"

    partial_scope = evaluate_methodology_rules(
        mtf_graph, [combined], instrument="XAUUSD", timeframe="H1"
    )
    assert partial_scope["assessments"][0]["applicability"] == "INSUFFICIENT_DATA"
    assert "market_structure:resulting_trend@M15" in partial_scope["assessments"][0]["missing_inputs"]


def test_evidence_nodes_require_stable_ids():
    node = bullish_node()
    del node["node_id"]
    with pytest.raises(ValueError, match="stable node_id"):
        evaluate_methodology_rules(
            graph([node]), [rule()], instrument="XAUUSD", timeframe="H1"
        )
