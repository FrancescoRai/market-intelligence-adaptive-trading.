import pandas as pd
import pytest

from market_intelligence.market_state import build_market_state, write_market_state


def test_market_state_is_versioned_and_filters_future_events(tmp_path):
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    features = bars.assign(true_range=[2.0, 2.0, 2.0], atr_2=[None, 2.0, 2.0])
    swings = pd.DataFrame([
        {"pivot_time": times[0], "confirmed_at": times[1], "event_type": "SWING_HIGH", "price": 2.0},
        {"pivot_time": times[1], "confirmed_at": times[-1] + pd.Timedelta(minutes=15), "event_type": "SWING_LOW", "price": 1.0},
    ])
    structure = pd.DataFrame([
        {"event_time": times[2], "event_type": "BREAK_ABOVE_SWING_HIGH", "structure_event": "BULLISH_INITIAL_BREAK"},
        {"event_time": times[-1] + pd.Timedelta(minutes=15), "event_type": "BREAK_BELOW_SWING_LOW", "structure_event": "BEARISH_CHOCH"},
    ])
    levels = pd.DataFrame([{
        "level_id": "DAY:2025-12-31:HIGH", "period_type": "DAY",
        "level_type": "PREVIOUS_DAY_HIGH", "price": 5.0,
        "reference_period": "2025-12-31", "available_at": times[1],
        "source_timeframe": "M15", "source": "MT5_BROKER_CFD",
    }])
    snapshot = build_market_state(
        bars, features, swings, structure, levels,
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert snapshot["market_state"]["regime"] == "UNKNOWN"
    assert len(snapshot["swing_points"]) == 1
    assert len(snapshot["structural_events"]) == 1
    assert len(snapshot["liquidity_levels"]) == 1
    assert snapshot["observations"]["latest_ohlc"]["time"] == times[1].isoformat()
    target = tmp_path / "market_state.json"
    write_market_state(snapshot, target)
    assert target.exists()



def test_market_state_exposes_only_fvgs_available_at_cutoff():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        "low": [0, 1, 2, 3], "close": [1.5, 2.5, 3.5, 4.5],
    })
    fvgs = pd.DataFrame([
        {"fvg_id": "FVG:KNOWN", "direction": "BULLISH", "lower": 2.0,
         "upper": 2.5, "available_at": times[1], "source_timeframe": "M15"},
        {"fvg_id": "FVG:FUTURE", "direction": "BEARISH", "lower": 3.0,
         "upper": 3.5, "available_at": times[3], "source_timeframe": "M15"},
    ])

    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(), fvg_events=fvgs,
    )

    assert snapshot["schema_version"] == "0.13.0"
    assert [item["fvg_id"] for item in snapshot["fair_value_gaps"]] == ["FVG:KNOWN"]
    assert pd.Timestamp(snapshot["fair_value_gaps"][0]["available_at"]) == times[1]


def test_market_state_requires_nonempty_bars():
    import pytest
    with pytest.raises(ValueError, match="without bars"):
        build_market_state(
            pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
            pd.DataFrame(), pd.DataFrame(), instrument="XAUUSD",
        )


def test_market_state_history_is_immutable_and_deduplicated(tmp_path):
    from market_intelligence.storage import SQLiteStore

    store = SQLiteStore(tmp_path / "metadata.sqlite")
    store.initialize()
    snapshot = {
        "schema_version": "0.1.0", "instrument": "XAUUSD",
        "as_of": "2026-01-01T00:00:00+00:00",
        "generated_at": "2026-01-01T00:01:00+00:00",
        "market_state": {"regime": "UNKNOWN"},
    }
    first = store.record_market_state(snapshot)
    second = store.record_market_state(snapshot)
    assert first == second
    assert store.counts()["market_state_snapshots"] == 1
    assert store.latest_market_state("XAUUSD") == snapshot

    newer = {**snapshot, "as_of": "2026-01-01T00:15:00+00:00"}
    store.record_market_state(newer)
    assert store.counts()["market_state_snapshots"] == 2
    assert store.latest_market_state("XAUUSD") == newer


def test_market_state_uses_only_bars_with_proven_close_availability():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        "low": [0, 1, 2, 3], "close": [1.5, 2.5, 3.5, 4.5],
    })
    features = bars.assign(true_range=[1.0, 2.0, 3.0, 4.0])

    snapshot = build_market_state(
        bars, features, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )

    assert snapshot["observations"]["status"] == "AVAILABLE"
    assert snapshot["observations"]["latest_ohlc"]["time"] == times[1].isoformat()
    assert snapshot["observations"]["latest_ohlc"]["available_at"] == times[2].isoformat()
    assert snapshot["observations"]["latest_ohlc"]["close"] == 2.5
    assert snapshot["observations"]["quantitative_features"]["true_range"] == 2.0


def test_market_state_returns_insufficient_data_without_completed_bar():
    times = pd.date_range("2026-01-01", periods=2, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2], "high": [2, 3],
        "low": [0, 1], "close": [1.5, 2.5],
    })

    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[0].isoformat(),
    )

    assert snapshot["observations"]["status"] == "INSUFFICIENT_DATA"
    assert snapshot["observations"]["latest_ohlc"] is None
    assert snapshot["market_state"]["regime"] == "UNKNOWN"
    assert snapshot["missing_information"] == [
        "No completed OHLC bar is provably available at as_of."
    ]



def test_market_state_exposes_combined_reference_levels_point_in_time():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        "low": [0, 1, 2, 3], "close": [1.5, 2.5, 3.5, 4.5],
    })
    previous = pd.DataFrame([{
        "level_id": "DAY:2025-12-31:PREVIOUS_DAY_HIGH",
        "period_type": "DAY", "level_type": "PREVIOUS_DAY_HIGH",
        "price": 5.0, "reference_period": "2025-12-31",
        "available_at": times[1], "source_timeframe": "M15",
        "source": "MT5_BROKER_CFD",
    }])
    sessions = pd.DataFrame([
        {
            "level_id": "SESSION:EU:2026-01-01:SESSION_HIGH",
            "session_name": "EU", "level_type": "SESSION_HIGH",
            "price": 6.0, "session_date": "2026-01-01",
            "timezone": "UTC", "session_start": "2026-01-01T08:00:00",
            "session_end": "2026-01-01T09:00:00",
            "available_at": times[2], "source_timeframe": "M15",
            "source": "MT5_BROKER_CFD",
        },
        {
            "level_id": "SESSION:EU:2026-01-01:FUTURE",
            "session_name": "EU", "level_type": "SESSION_LOW",
            "price": 0.5, "session_date": "2026-01-01",
            "timezone": "UTC", "session_start": "2026-01-01T08:00:00",
            "session_end": "2026-01-01T09:00:00",
            "available_at": times[3], "source_timeframe": "M15",
            "source": "MT5_BROKER_CFD",
        },
    ])
    combined = pd.concat([previous, sessions], ignore_index=True, sort=False)

    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), previous,
        reference_levels=combined,
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )

    assert snapshot["schema_version"] == "0.13.0"
    assert len(snapshot["liquidity_levels"]) == 1
    assert [item["level_type"] for item in snapshot["reference_levels"]] == [
        "PREVIOUS_DAY_HIGH", "SESSION_HIGH"
    ]
    assert snapshot["reference_levels"][0]["reference_period"] == "2025-12-31"
    assert snapshot["reference_levels"][1]["session_name"] == "EU"


def test_market_state_filters_fvg_interactions_by_available_at():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        "low": [0, 1, 2, 3], "close": [1.5, 2.5, 3.5, 4.5],
    })
    interactions = pd.DataFrame([
        {"interaction_id": "KNOWN", "fvg_id": "GAP", "event_type": "ZONE_INTERACTION",
         "event_time": times[1], "available_at": times[2]},
        {"interaction_id": "FUTURE", "fvg_id": "GAP", "event_type": "MIDPOINT_REACHED",
         "event_time": times[2], "available_at": times[3]},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
        fvg_interactions=interactions,
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert [item["interaction_id"] for item in snapshot["fvg_interactions"]] == ["KNOWN"]



def test_market_state_includes_supplied_evidence_graph():
    times = pd.date_range("2026-01-01", periods=2, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2], "high": [2, 3],
        "low": [0, 1], "close": [1.5, 2.5],
    })
    graph = {
        "schema_version": "evidence-graph/0.2.0",
        "node_count": 1, "edge_count": 0,
        "nodes": [{"node_id": "ev_1"}], "edges": [],
    }
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="EURUSD", as_of=times[1].isoformat(),
        evidence_graph=graph,
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert snapshot["evidence_graph"] == graph



def test_market_state_exposes_competing_evidence_bundles():
    times = pd.date_range("2026-01-01", periods=2, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2], "high": [2, 3],
        "low": [0, 1], "close": [1.5, 2.5],
    })
    bundles = [{"hypothesis": "BULLISH"}, {"hypothesis": "BEARISH"}]
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="EURUSD", as_of=times[1].isoformat(),
        evidence_bundles=bundles,
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert snapshot["evidence_bundles"] == bundles



def test_market_state_exposes_scenario_evaluations():
    times = pd.date_range("2026-01-01", periods=2, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2], "high": [2, 3],
        "low": [0, 1], "close": [1.5, 2.5],
    })
    scenarios = [{"scenario_id": "S1", "status": "WAITING"}]
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="EURUSD", as_of=times[1].isoformat(),
        scenarios=scenarios,
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert snapshot["scenarios"] == scenarios



def test_market_state_derives_direction_from_latest_causal_structure_event():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3, 4], "high": [2, 3, 4, 5],
        "low": [0, 1, 2, 3], "close": [1.5, 2.5, 3.5, 4.5],
    })
    structure = pd.DataFrame([
        {"event_time": times[1], "structure_event": "BULLISH_INITIAL_BREAK",
         "resulting_trend": "BULLISH"},
        {"event_time": times[2], "structure_event": "BEARISH_CHOCH",
         "resulting_trend": "BEARISH"},
        {"event_time": times[3], "structure_event": "BULLISH_BOS_FUTURE",
         "resulting_trend": "BULLISH"},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), structure, pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )
    assert snapshot["market_state"]["direction"] == "BEARISH"
    assert snapshot["market_state"]["direction_status"] == "AVAILABLE"
    assert snapshot["market_state"]["direction_evidence"]["structure_event"] == "BEARISH_CHOCH"


def test_market_state_keeps_direction_unknown_when_latest_events_conflict():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    structure = pd.DataFrame([
        {"event_time": times[1], "structure_event": "BULLISH_BOS",
         "resulting_trend": "BULLISH"},
        {"event_time": times[1], "structure_event": "BEARISH_CHOCH",
         "resulting_trend": "BEARISH"},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), structure, pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )
    assert snapshot["market_state"]["direction"] == "UNKNOWN"
    assert snapshot["market_state"]["direction_status"] == "CONFLICTING_EVIDENCE"


def test_market_state_does_not_infer_direction_without_completed_bar():
    times = pd.date_range("2026-01-01", periods=2, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2], "high": [2, 3],
        "low": [0, 1], "close": [1.5, 2.5],
    })
    structure = pd.DataFrame([
        {"event_time": times[1], "structure_event": "BULLISH_INITIAL_BREAK",
         "resulting_trend": "BULLISH"},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), structure, pd.DataFrame(),
        instrument="XAUUSD", as_of=times[0].isoformat(),
    )
    assert snapshot["market_state"]["direction"] == "UNKNOWN"
    assert snapshot["market_state"]["direction_status"] == "INSUFFICIENT_DATA"



def test_market_state_embeds_point_in_time_mtf_and_methodology_assessments():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    mtf = {
        "schema_version": "0.3.0",
        "as_of": times[2].isoformat(),
        "alignment": "CONFLICTING_TIMEFRAME_EVIDENCE",
        "timeframes": {"H1": {"status": "AVAILABLE"}, "M15": {"status": "AVAILABLE"}},
    }
    assessment = {
        "instrument": "XAUUSD",
        "timeframe": "H1",
        "as_of": times[2].isoformat(),
        "methodology_id": "WYCKOFF",
        "applicability": "PARTIALLY_APPLICABLE",
        "supporting_evidence_ids": ["event-1"],
        "contradicting_evidence_ids": ["event-2"],
    }
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
        multi_timeframe_context=mtf, methodology_assessments=[assessment],
    )
    assert snapshot["schema_version"] == "0.13.0"
    assert snapshot["analysis_version"] == "mie-0.4.0"
    assert snapshot["multi_timeframe_context"]["alignment"] == "CONFLICTING_TIMEFRAME_EVIDENCE"
    assert snapshot["methodology_assessments"][0]["methodology_id"] == "WYCKOFF"
    assert any("conflicting" in item.lower() for item in snapshot["uncertainties"])


def test_market_state_rejects_future_methodology_assessment():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    assessment = {
        "instrument": "XAUUSD",
        "as_of": (times[2] + pd.Timedelta(minutes=1)).isoformat(),
    }
    try:
        build_market_state(
            bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
            instrument="XAUUSD", as_of=times[2].isoformat(),
            methodology_assessments=[assessment],
        )
    except ValueError as exc:
        assert "newer than Market State" in str(exc)
    else:
        raise AssertionError("Future methodology assessment must be rejected")


def test_market_state_rejects_mismatched_methodology_instrument():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    assessment = {"instrument": "NAS100", "as_of": times[2].isoformat()}
    try:
        build_market_state(
            bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
            instrument="XAUUSD", as_of=times[2].isoformat(),
            methodology_assessments=[assessment],
        )
    except ValueError as exc:
        assert "instrument does not match" in str(exc)
    else:
        raise AssertionError("Mismatched instrument must be rejected")



def test_market_state_filters_future_vwap_references_and_preserves_feed_semantics():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    vwap = pd.DataFrame([
        {"reference_id": "known", "available_at": times[2],
         "vwap": 1.9, "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED"},
        {"reference_id": "future", "available_at": times[2] + pd.Timedelta(minutes=15),
         "vwap": 2.9, "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED"},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(),
        vwap_references=vwap,
    )
    assert [item["reference_id"] for item in snapshot["vwap_references"]] == ["known"]
    assert any("feed-specific" in item for item in snapshot["uncertainties"])


def test_market_state_rejects_vwap_reference_without_available_at():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    with pytest.raises(ValueError, match="require available_at"):
        build_market_state(
            bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
            instrument="XAUUSD", as_of=times[2].isoformat(),
            vwap_references=pd.DataFrame([{"reference_id": "missing-time", "vwap": 2.0}]),
        )



def test_market_state_exposes_only_available_bar_profile_proxy_bins():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    profiles = pd.DataFrame([
        {"profile_id": "P1", "bin_index": 1, "available_at": times[1],
         "metric_namespace": "BAR_VOLUME_PROXY_AT_PRICE", "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED"},
        {"profile_id": "P1", "bin_index": 2, "available_at": times[2] + pd.Timedelta(minutes=15),
         "metric_namespace": "BAR_VOLUME_PROXY_AT_PRICE", "volume_semantics_status": "DECLARED_NOT_INDEPENDENTLY_VERIFIED"},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="XAUUSD", as_of=times[2].isoformat(), bar_volume_profile=profiles,
    )
    assert len(snapshot["bar_volume_profile"]) == 1
    assert snapshot["bar_volume_profile"][0]["bin_index"] == 1
    assert any("not trade-level Volume-at-Price" in item for item in snapshot["uncertainties"])


def test_market_state_exposes_only_available_tpo_proxy_bins():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    tpo = pd.DataFrame([
        {"profile_id": "T1", "bin_index": 1, "available_at": times[1],
         "metric_namespace": "BAR_RANGE_TPO_PROXY", "tpo_count": 2},
        {"profile_id": "T1", "bin_index": 2, "available_at": times[2] + pd.Timedelta(minutes=15),
         "metric_namespace": "BAR_RANGE_TPO_PROXY", "tpo_count": 1},
    ])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="NQ", as_of=times[2].isoformat(), bar_range_tpo=tpo,
    )
    assert len(snapshot["bar_range_tpo"]) == 1
    assert snapshot["bar_range_tpo"][0]["bin_index"] == 1
    assert any("TPO is a bar-range proxy" in item for item in snapshot["uncertainties"])

def test_market_state_exposes_initial_balance_and_flags_developing_status():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    ib = pd.DataFrame([{
        "initial_balance_id": "IB:1", "available_at": times[1],
        "status": "DEVELOPING", "ib_high": 2.0, "ib_low": 0.0,
        "metric_namespace": "INITIAL_BALANCE_OHLC",
    }])
    snapshot = build_market_state(
        bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
        instrument="NQ", as_of=times[2].isoformat(), initial_balance=ib,
    )
    assert len(snapshot["initial_balance"]) == 1
    assert snapshot["initial_balance"][0]["status"] == "DEVELOPING"
    assert any("Initial Balance is developing" in item for item in snapshot["uncertainties"])

def test_market_state_exposes_causal_initial_balance_extensions():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({"time": times, "open": [1, 2, 3], "high": [2, 3, 4], "low": [0, 1, 2], "close": [1.5, 2.5, 3.5]})
    extensions = pd.DataFrame([{"extension_id": "known", "available_at": times[1], "extension_multiple": 1.0, "up_reached": True}, {"extension_id": "future", "available_at": times[2] + pd.Timedelta(minutes=1), "extension_multiple": 2.0, "up_reached": False}])
    snapshot = build_market_state(bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), instrument="NQ", as_of=times[2].isoformat(), initial_balance_extensions=extensions)
    assert [r["extension_id"] for r in snapshot["initial_balance_extensions"]] == ["known"]
    assert any("extensions are descriptive OHLC" in u for u in snapshot["uncertainties"])


def test_market_state_rejects_extension_without_available_at():
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({"time": times, "open": [1, 2, 3], "high": [2, 3, 4], "low": [0, 1, 2], "close": [1.5, 2.5, 3.5]})
    with pytest.raises(ValueError, match="require available_at"):
        build_market_state(bars, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), instrument="NQ", initial_balance_extensions=pd.DataFrame([{"extension_id": "missing"}]))
