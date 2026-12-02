from __future__ import annotations

from market_intelligence.forecast_integration import build_scenario_ledger_records
from market_intelligence.forecast_ledger import validate_forecast_record


def context_with_scenarios(statuses):
    scenarios = []
    definitions = []
    for scenario_id, status in statuses:
        definition = {
            "scenario_id": scenario_id,
            "horizon_minutes": 60,
            "evaluation": {
                "schema_version": "forecast-evaluation/0.1.0",
                "metric": "closed_bar_threshold",
                "timeframe": "M15",
                "field": "close",
                "operator": "gt",
                "threshold": 21000,
            },
        }
        result = {
            "scenario_id": scenario_id,
            "schema_version": "scenario-evaluation/0.2.0",
            "title": f"{scenario_id} conditional scenario",
            "hypothesis": "BULLISH",
            "timeframe": "MULTI",
            "status": status,
            "coverage": {"missing_sources": []},
            "trigger_evaluations": [{"matched": status == "ACTIVE", "matched_node_ids": ["ev_trigger"]}],
            "invalidation_evaluations": [],
            "trigger_definitions": [{"source_collection": "structure_events"}],
            "invalidation_definitions": [],
            "limitations": [],
        }
        definitions.append(definition)
        scenarios.append(result)
    context = {
        "instrument": "NAS100",
        "as_of": "2026-11-24T13:00:00Z",
        "scenarios": scenarios,
        "evidence_graph": {
            "schema_version": "evidence-graph/0.2.0",
            "nodes": [
                {"node_id": "ev_trigger", "available_at": "2026-11-24T12:59:00Z"}
            ],
        },
        "historical_context": {"schema_version": "market-history-context/0.1.0"},
    }
    return context, definitions


def test_active_scenario_becomes_conditional_forecast():
    context, definitions = context_with_scenarios([("breakout", "ACTIVE")])
    records = build_scenario_ledger_records(
        context, definitions, issued_at="2026-11-24T13:01:00Z"
    )
    assert len(records) == 1
    assert records[0]["record_type"] == "FORECAST"
    assert records[0]["scenario"]["scenario_id"] == "breakout"
    assert records[0]["evaluation"] == definitions[0]["evaluation"]
    assert records[0]["timeframe"] == definitions[0]["evaluation"]["timeframe"]
    assert records[0]["scenario_timeframe"] == "MULTI"


def test_non_active_scenario_becomes_explicit_no_trade():
    context, definitions = context_with_scenarios([("pullback", "WAITING")])
    records = build_scenario_ledger_records(
        context, definitions, issued_at="2026-11-24T13:01:00Z"
    )
    assert len(records) == 1
    assert records[0]["record_type"] == "NO_TRADE"
    assert records[0]["assumptions"]["status_at_issuance"] == "WAITING"
    assert "not ACTIVE" in records[0]["no_trade_reason"]


def test_each_scenario_is_preserved_without_majority_vote():
    context, definitions = context_with_scenarios([
        ("bull", "ACTIVE"), ("bear", "WAITING")
    ])
    records = build_scenario_ledger_records(
        context, definitions, issued_at="2026-11-24T13:01:00Z"
    )
    assert [item["record_type"] for item in records] == ["FORECAST", "NO_TRADE"]
    assert records[0]["assumptions"]["alternative_scenario_states"][0]["scenario_id"] == "bear"
    assert records[1]["assumptions"]["alternative_scenario_states"][0]["scenario_id"] == "bull"


def test_ledger_bridge_requires_predeclared_evaluation():
    context, definitions = context_with_scenarios([("breakout", "ACTIVE")])
    definitions[0].pop("evaluation")
    import pytest
    with pytest.raises(ValueError, match="evaluation object"):
        build_scenario_ledger_records(
            context, definitions, issued_at="2026-11-24T13:01:00Z"
        )


def test_ledger_bridge_rejects_future_evidence_and_historical_issuance():
    context, definitions = context_with_scenarios([("breakout", "ACTIVE")])
    context["evidence_graph"]["nodes"][0]["available_at"] = "2026-11-24T13:02:00Z"
    import pytest
    with pytest.raises(ValueError, match="after information_cutoff"):
        build_scenario_ledger_records(
            context, definitions, issued_at="2026-11-24T13:03:00Z"
        )
    context["evidence_graph"]["nodes"][0]["available_at"] = "2026-11-24T12:59:00Z"
    with pytest.raises(ValueError, match="cannot precede"):
        build_scenario_ledger_records(
            context, definitions, issued_at="2026-11-24T12:59:00Z"
        )



def test_ledger_bridge_rejects_unknown_scenario_status():
    context, definitions = context_with_scenarios([("breakout", "MAYBE")])
    import pytest
    with pytest.raises(ValueError, match="Unsupported scenario status"):
        build_scenario_ledger_records(
            context, definitions, issued_at="2026-11-24T13:01:00Z"
        )


def test_forecast_snapshot_preserves_evaluation_and_all_evidence_ids():
    context, definitions = context_with_scenarios([("breakout", "ACTIVE")])
    context["evidence_graph"]["nodes"].append({
        "node_id": "ev_second",
        "available_at": "2026-11-24T12:58:00Z",
    })
    record = build_scenario_ledger_records(
        context, definitions, issued_at="2026-11-24T13:01:00Z"
    )[0]
    assert {item["evidence_id"] for item in record["evidence_refs"]} == {
        "ev_trigger", "ev_second"
    }
    assert record["context_refs"]["evidence_node_count"] == 2
    assert record["evaluation"] == definitions[0]["evaluation"]



def test_both_forecast_and_no_trade_bridge_records_satisfy_ledger_contract():
    context, definitions = context_with_scenarios([
        ("active", "ACTIVE"), ("waiting", "WAITING")
    ])
    records = build_scenario_ledger_records(
        context, definitions, issued_at="2026-11-24T13:01:00Z"
    )
    normalized = [validate_forecast_record(record) for record in records]
    assert [item["record_type"] for item in normalized] == ["FORECAST", "NO_TRADE"]
