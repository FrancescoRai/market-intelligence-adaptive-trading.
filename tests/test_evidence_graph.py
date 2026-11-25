import pandas as pd
import pytest

from market_intelligence.evidence_graph import build_evidence_graph, merge_evidence_graphs


def test_graph_links_only_explicit_fvg_and_structure_references():
    times = pd.date_range("2026-01-01", periods=5, freq="15min", tz="UTC")
    sources = {
        "swing_points": pd.DataFrame([{
            "pivot_time": times[0], "confirmed_at": times[1],
            "event_type": "SWING_HIGH", "price": 10.0,
        }]),
        "structure_events": pd.DataFrame([{
            "event_time": times[3], "level_pivot_time": times[0],
            "event_type": "BREAK_ABOVE_SWING_HIGH",
            "structure_event": "BULLISH_INITIAL_BREAK",
        }]),
        "fair_value_gaps": pd.DataFrame([{
            "fvg_id": "FVG:1", "available_at": times[1],
            "direction": "BULLISH", "lower": 9.0, "upper": 9.5,
            "source": "MT5_BROKER_CFD",
        }]),
        "fvg_interactions": pd.DataFrame([{
            "interaction_id": "FVG:1:ZONE_INTERACTION",
            "fvg_id": "FVG:1", "event_time": times[2],
            "available_at": times[3], "event_type": "ZONE_INTERACTION",
        }]),
        "liquidity_pools": pd.DataFrame(),
    }

    graph = build_evidence_graph(
        sources, as_of=times[3].isoformat(),
        instrument="EURUSD", timeframe="M15",
    )

    assert graph["node_count"] == 4
    assert graph["edge_count"] == 2
    assert {edge["relation"] for edge in graph["edges"]} == {
        "INTERACTS_WITH", "BREAKS_LEVEL_DEFINED_BY"
    }
    assert graph["relationship_policy"]["support_and_contrary"] == "NOT_INFERRED"
    assert all(edge["basis"].startswith("EXPLICIT_") for edge in graph["edges"])


def test_graph_is_deterministic_and_excludes_future_evidence():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    sources = {
        "fair_value_gaps": pd.DataFrame([
            {"fvg_id": "KNOWN", "available_at": times[0], "direction": "BULLISH"},
            {"fvg_id": "FUTURE", "available_at": times[2], "direction": "BEARISH"},
        ])
    }

    first = build_evidence_graph(
        sources, as_of=times[1].isoformat(), instrument="EURUSD", timeframe="M15"
    )
    second = build_evidence_graph(
        sources, as_of=times[1].isoformat(), instrument="EURUSD", timeframe="M15"
    )

    assert first == second
    assert [node["source_identity"] for node in first["nodes"]] == ["KNOWN"]


def test_graph_rejects_duplicate_source_identity():
    timestamp = pd.Timestamp("2026-01-01T00:00:00Z")
    sources = {
        "fair_value_gaps": pd.DataFrame([
            {"fvg_id": "DUPLICATE", "available_at": timestamp},
            {"fvg_id": "DUPLICATE", "available_at": timestamp},
        ])
    }

    with pytest.raises(ValueError, match="Duplicate identity"):
        build_evidence_graph(
            sources, as_of=timestamp.isoformat(),
            instrument="EURUSD", timeframe="M15",
        )


def test_graph_rejects_unregistered_source_collection():
    with pytest.raises(ValueError, match="Unsupported evidence sources"):
        build_evidence_graph(
            {"invented_source": pd.DataFrame()},
            as_of="2026-01-01T00:00:00Z",
            instrument="EURUSD", timeframe="M15",
        )



def test_graph_links_liquidity_state_to_pool_and_includes_reference_levels():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    sources = {
        "liquidity_pools": pd.DataFrame([{
            "level_id": "POOL:1", "available_at": times[0],
            "level_type": "EQUAL_HIGHS_POOL", "price": 1.25,
        }]),
        "liquidity_state_events": pd.DataFrame([{
            "level_id": "POOL:1", "event_time": times[1],
            "state": "TESTED", "level_price": 1.25,
        }]),
        "reference_levels": pd.DataFrame([{
            "level_id": "PREVIOUS_DAY_HIGH:2025-12-31",
            "available_at": times[0], "level_type": "PREVIOUS_DAY_HIGH",
            "price": 1.3,
        }]),
    }

    graph = build_evidence_graph(
        sources, as_of=times[2].isoformat(),
        instrument="EURUSD", timeframe="M15",
    )

    assert graph["node_count"] == 3
    assert graph["edge_count"] == 1
    assert graph["edges"][0]["relation"] == "OBSERVES_LIQUIDITY_POOL_STATE"
    assert graph["edges"][0]["basis"] == "EXPLICIT_LEVEL_ID_REFERENCE"
    assert {node["node_type"] for node in graph["nodes"]} == {
        "LIQUIDITY_POOL", "LIQUIDITY_STATE_EVENT", "REFERENCE_LEVEL"
    }



def test_graph_reports_supplied_empty_sources_in_coverage():
    graph = build_evidence_graph(
        {"fair_value_gaps": pd.DataFrame(), "reference_levels": pd.DataFrame()},
        as_of="2026-01-01T00:00:00Z",
        instrument="EURUSD", timeframe="M15",
    )
    assert graph["schema_version"] == "evidence-graph/0.6.0"
    assert graph["source_coverage"] == {
        "fair_value_gaps": {"eligible_rows": 0, "included_nodes": 0},
        "reference_levels": {"eligible_rows": 0, "included_nodes": 0},
    }



def test_merge_evidence_graphs_preserves_timeframe_and_filters_future_nodes():
    cutoff = "2026-01-01T02:00:00+00:00"
    graphs = {
        "H1": {
            "instrument": "EURUSD", "timeframe": "H1",
            "as_of": cutoff,
            "source_coverage": {"swing_points": {"eligible_rows": 1, "included_nodes": 1}},
            "nodes": [
                {"node_id": "h1-known", "source_collection": "swing_points", "instrument": "EURUSD", "timeframe": "H1",
                 "available_at": "2026-01-01T01:00:00+00:00"},
                {"node_id": "h1-future", "source_collection": "swing_points", "instrument": "EURUSD", "timeframe": "H1",
                 "available_at": "2026-01-01T03:00:00+00:00"},
            ],
            "edges": [],
        },
        "M15": {
            "instrument": "EURUSD", "timeframe": "M15",
            "as_of": cutoff,
            "source_coverage": {"fair_value_gaps": {"eligible_rows": 1, "included_nodes": 1}},
            "nodes": [
                {"node_id": "m15-known", "source_collection": "fair_value_gaps", "instrument": "EURUSD", "timeframe": "M15",
                 "available_at": "2026-01-01T01:45:00+00:00"},
            ],
            "edges": [],
        },
    }

    merged = merge_evidence_graphs(graphs, as_of=cutoff, instrument="EURUSD")

    assert merged["timeframe"] == "MULTI"
    assert merged["timeframes"] == ["H1", "M15"]
    assert {node["node_id"] for node in merged["nodes"]} == {"h1-known", "m15-known"}
    assert merged["source_coverage"]["swing_points"]["included_nodes"] == 1
    assert merged["relationship_policy"]["cross_timeframe_directional_voting"] == "PROHIBITED"


def test_merge_evidence_graphs_rejects_duplicate_node_ids():
    base = {
        "instrument": "EURUSD", "as_of": "2026-01-01T01:00:00+00:00",
        "source_coverage": {}, "edges": [],
    }
    graphs = {
        "H1": {**base, "timeframe": "H1", "nodes": [{
            "node_id": "duplicate", "instrument": "EURUSD", "timeframe": "H1", "available_at": "2026-01-01T00:30:00+00:00"
        }]},
        "M15": {**base, "timeframe": "M15", "nodes": [{
            "node_id": "duplicate", "instrument": "EURUSD", "timeframe": "M15", "available_at": "2026-01-01T00:45:00+00:00"
        }]},
    }
    with pytest.raises(ValueError, match="Duplicate evidence node ID"):
        merge_evidence_graphs(
            graphs, as_of="2026-01-01T01:00:00+00:00", instrument="EURUSD"
        )



def test_merge_evidence_graphs_preserves_source_coverage_per_timeframe():
    cutoff = "2026-01-01T02:00:00+00:00"
    graphs = {
        "H1": {
            "instrument": "EURUSD", "timeframe": "H1", "as_of": cutoff,
            "source_coverage": {
                "structure_events": {"eligible_rows": 1, "included_nodes": 1},
                "reference_levels": {"eligible_rows": 0, "included_nodes": 0},
            },
            "nodes": [{
                "node_id": "h1-event", "instrument": "EURUSD", "timeframe": "H1",
                "source_collection": "structure_events",
                "available_at": "2026-01-01T01:00:00+00:00",
            }],
            "edges": [],
        },
        "M15": {
            "instrument": "EURUSD", "timeframe": "M15", "as_of": cutoff,
            "source_coverage": {
                "structure_events": {"eligible_rows": 0, "included_nodes": 0},
            },
            "nodes": [], "edges": [],
        },
    }

    merged = merge_evidence_graphs(graphs, as_of=cutoff, instrument="EURUSD")

    assert merged["source_coverage_by_timeframe"]["H1"]["structure_events"]["included_nodes"] == 1
    assert merged["source_coverage_by_timeframe"]["H1"]["reference_levels"]["included_nodes"] == 0
    assert merged["source_coverage_by_timeframe"]["M15"]["structure_events"]["included_nodes"] == 0
    assert "reference_levels" not in merged["source_coverage_by_timeframe"]["M15"]


def test_merge_evidence_graphs_rejects_node_timeframe_mismatch():
    graph = {
        "instrument": "EURUSD", "timeframe": "H1",
        "as_of": "2026-01-01T01:00:00+00:00",
        "source_coverage": {}, "edges": [],
        "nodes": [{
            "node_id": "wrong-timeframe", "instrument": "EURUSD", "timeframe": "M15",
            "available_at": "2026-01-01T00:30:00+00:00",
        }],
    }

    with pytest.raises(ValueError, match="instrument/timeframe mismatch"):
        merge_evidence_graphs({"H1": graph}, as_of=graph["as_of"], instrument="EURUSD")



def test_graph_registers_vwap_as_a_feed_specific_benchmark_reference():
    timestamp = pd.Timestamp("2026-01-01T01:00:00Z")
    graph = build_evidence_graph(
        {"vwap_references": pd.DataFrame([{
            "reference_id": "vwap-session-1",
            "available_at": timestamp,
            "vwap": 2050.5,
            "volume_type": "BROKER_TICK_VOLUME",
            "volume_source": "MT5_BROKER_CFD:Demo",
        }])},
        as_of=timestamp.isoformat(), instrument="XAUUSD", timeframe="M15",
    )
    node = graph["nodes"][0]
    assert node["node_type"] == "VWAP_REFERENCE"
    assert node["source_collection"] == "vwap_references"
    assert node["payload"]["volume_type"] == "BROKER_TICK_VOLUME"



def test_graph_registers_bar_volume_profile_bins_as_proxy_evidence():
    timestamp = pd.Timestamp("2026-01-01T01:00:00Z")
    graph = build_evidence_graph(
        {"bar_volume_profile": pd.DataFrame([{
            "profile_id": "profile-1", "bin_index": 100,
            "available_at": timestamp, "metric_namespace": "BAR_VOLUME_PROXY_AT_PRICE",
            "poc_price": 100.5, "volume_type": "BROKER_TICK_VOLUME",
            "source": "MT5_BROKER_CFD", "detector_version": "bar-price-profile/0.1.0",
        }])},
        as_of=timestamp.isoformat(), instrument="XAUUSD", timeframe="M15",
    )
    assert graph["node_count"] == 1
    assert graph["nodes"][0]["node_type"] == "BAR_PROFILE_BIN"
    assert graph["nodes"][0]["payload"]["metric_namespace"] == "BAR_VOLUME_PROXY_AT_PRICE"
    assert graph["nodes"][0]["source"] == "MT5_BROKER_CFD"
    assert graph["nodes"][0]["detector_version"] == "bar-price-profile/0.1.0"


def test_graph_registers_tpo_profile_bins_as_distinct_proxy_evidence():
    timestamp = pd.Timestamp("2026-01-01T01:00:00Z")
    graph = build_evidence_graph(
        {"bar_range_tpo": pd.DataFrame([{
            "profile_id": "tpo-1", "bin_index": 100,
            "available_at": timestamp, "metric_namespace": "BAR_RANGE_TPO_PROXY",
            "tpo_count": 3, "source": "MT5_BROKER_CFD",
            "detector_version": "bar-range-tpo/0.1.0",
        }])},
        as_of=timestamp.isoformat(), instrument="NQ", timeframe="M15",
    )
    assert graph["node_count"] == 1
    assert graph["nodes"][0]["node_type"] == "TPO_PROFILE_BIN"
    assert graph["nodes"][0]["payload"]["metric_namespace"] == "BAR_RANGE_TPO_PROXY"
    assert graph["nodes"][0]["source"] == "MT5_BROKER_CFD"

def test_graph_registers_initial_balance_as_derived_session_evidence():
    timestamp = pd.Timestamp("2026-01-01T10:00:00Z")
    graph = build_evidence_graph(
        {"initial_balance": pd.DataFrame([{
            "initial_balance_id": "IB:1", "available_at": timestamp,
            "metric_namespace": "INITIAL_BALANCE_OHLC", "status": "COMPLETE",
            "source": "MT5_BROKER_CFD", "detector_version": "initial-balance-ohlc/0.1.0",
        }])},
        as_of=timestamp.isoformat(), instrument="NQ", timeframe="M15",
    )
    assert graph["node_count"] == 1
    assert graph["nodes"][0]["node_type"] == "INITIAL_BALANCE"
    assert graph["nodes"][0]["epistemic_class"] == "DERIVED_EVENT"

def test_graph_registers_initial_balance_extension_tracker_evidence():
    timestamp = pd.Timestamp("2026-01-01T10:30:00Z")
    graph = build_evidence_graph({"initial_balance_extensions": pd.DataFrame([{"extension_id": "ibe:1", "initial_balance_id": "IB:1", "available_at": timestamp, "metric_namespace": "INITIAL_BALANCE_EXTENSION_OHLC", "extension_multiple": 1.0, "up_reached": True, "observation_basis": "COMPLETED_OHLC_RANGE", "source": "OHLC_PROXY", "detector_version": "ib-extension/0.1.0"}])}, as_of=timestamp.isoformat(), instrument="NQ", timeframe="M15")
    assert graph["node_count"] == 1
    node = graph["nodes"][0]
    assert node["node_type"] == "INITIAL_BALANCE_EXTENSION"
    assert node["payload"]["metric_namespace"] == "INITIAL_BALANCE_EXTENSION_OHLC"
    assert node["payload"]["observation_basis"] == "COMPLETED_OHLC_RANGE"
