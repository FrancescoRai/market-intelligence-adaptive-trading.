from __future__ import annotations

import pandas as pd
import pytest

from market_intelligence.replay import build_scenario_replay, write_replay_report


def frames():
    frame = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-11-24T12:45:00Z",
            "2026-11-24T13:00:00Z",
            "2026-11-24T13:15:00Z",
            "2026-11-24T13:30:00Z",
        ]),
        "open": [100, 101, 102, 103],
        "high": [102, 103, 104, 105],
        "low": [99, 100, 101, 102],
        "close": [101, 102, 103, 104],
    })
    return {"M15": frame}


def graph():
    return {
        "schema_version": "evidence-graph/0.2.0",
        "instrument": "NAS100",
        "timeframe": "M15",
        "as_of": "2026-11-24T13:30:00Z",
        "source_coverage": {
            "structure_events": {"eligible_rows": 1, "included_nodes": 1}
        },
        "nodes": [{
            "node_id": "ev_break",
            "instrument": "NAS100",
            "timeframe": "M15",
            "source_collection": "structure_events",
            "available_at": "2026-11-24T13:15:00Z",
            "structure_event": "BOS_UP",
        }],
        "edges": [],
    }


def definitions():
    return [{
        "scenario_id": "breakout",
        "title": "Breakout acceptance",
        "hypothesis": "BULLISH",
        "timeframe": "MULTI",
        "timeframes": ["M15"],
        "horizon_minutes": 60,
        "required_sources": [{"source_collection": "structure_events", "timeframe": "M15"}],
        "triggers": [{
            "source_collection": "structure_events",
            "timeframe": "M15",
            "field": "structure_event",
            "operator": "eq",
            "value": "BOS_UP",
        }],
        "invalidations": [],
    }]


def test_replay_excludes_future_evidence_then_includes_it_when_available():
    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
    )
    assert report["snapshot_count"] == 3
    assert report["snapshots"][0]["evidence_graph"]["node_count"] == 0
    assert report["snapshots"][0]["scenarios"][0]["status"] == "WAITING"
    assert report["snapshots"][1]["evidence_graph"]["node_count"] == 1
    assert report["snapshots"][1]["scenarios"][0]["status"] == "ACTIVE"



def test_replay_includes_separate_empty_macro_graph_when_archive_is_empty():
    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
        macro_observations=[],
    )
    assert report["parameters"]["macro_observations_included"] is True
    macro = report["snapshots"][0]["macro_context"]
    assert macro["scope"] == "US_MACRO_DAILY"
    assert macro["node_count"] == 0
    assert macro["edge_count"] == 0
    assert macro["latest_features"] == []


def test_replay_marks_macro_context_not_included_when_not_supplied():
    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
    )
    assert report["parameters"]["macro_observations_included"] is False
    assert report["snapshots"][0]["macro_context"]["status"] == "NOT_INCLUDED"


def test_replay_rejects_naive_time_and_unknown_clock_timeframe():
    with pytest.raises(ValueError, match="timezone-aware"):
        build_scenario_replay(
            instrument="NAS100", timeframe_frames=frames(),
            structure_events={"M15": pd.DataFrame()}, evidence_graphs={"M15": graph()},
            scenario_definitions=definitions(), start_at="2026-11-24T13:00:00",
            end_at="2026-11-24T13:30:00Z", clock_timeframe="M15",
        )
    with pytest.raises(ValueError, match="not available"):
        build_scenario_replay(
            instrument="NAS100", timeframe_frames=frames(),
            structure_events={"M15": pd.DataFrame()}, evidence_graphs={"M15": graph()},
            scenario_definitions=definitions(), start_at="2026-11-24T13:00:00Z",
            end_at="2026-11-24T13:30:00Z", clock_timeframe="H1",
        )


def test_replay_is_deterministic_for_identical_inputs():
    kwargs = {
        "instrument": "NAS100",
        "timeframe_frames": frames(),
        "structure_events": {"M15": pd.DataFrame()},
        "evidence_graphs": {"M15": graph()},
        "scenario_definitions": definitions(),
        "start_at": "2026-11-24T13:00:00Z",
        "end_at": "2026-11-24T13:30:00Z",
        "clock_timeframe": "M15",
    }
    first = build_scenario_replay(**kwargs)
    second = build_scenario_replay(**kwargs)
    assert first["replay_id"] == second["replay_id"]
    assert first["snapshots"] == second["snapshots"]



def test_replay_report_write_is_immutable_and_idempotent(tmp_path):
    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
    )
    target = tmp_path / "replay.json"
    assert write_replay_report(report, target) == target
    assert write_replay_report(report, target) == target
    changed = dict(report, method="ALTERED")
    with pytest.raises(ValueError, match="different content"):
        write_replay_report(changed, target)
