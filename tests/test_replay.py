from __future__ import annotations

import pandas as pd
import hashlib
import pytest
from datetime import date, datetime, timezone
from decimal import Decimal

from market_intelligence.bls_data import (
    API_URL, BLS_SERIES, SOURCE_ID, observation_version_id,
)
from market_intelligence.macro_data import MacroObservation, stable_observation_id
from market_intelligence.economic_calendar import (
    BLS_RELEASES,
    SCHEMA_VERSION as BLS_EVENT_SCHEMA_VERSION,
    SOURCE_ID as BLS_CALENDAR_SOURCE_ID,
)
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
            "payload": {"structure_event": "BOS_UP"},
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
    assert report["snapshots"][0]["scenarios"][0]["status"] == "INSUFFICIENT_DATA"
    assert report["snapshots"][1]["evidence_graph"]["node_count"] == 1
    assert report["snapshots"][1]["scenarios"][0]["status"] == "ACTIVE"
    assert report["episode_count"] == 2
    waiting, active = report["episodes"]
    assert waiting["scenario_status"] == "INSUFFICIENT_DATA"
    assert active["scenario_status"] == "ACTIVE"
    assert waiting["replay_cutoff_interval"]["start_at"] == "2026-11-24T13:00:00+00:00"
    assert active["replay_cutoff_interval"]["start_at"] == "2026-11-24T13:15:00+00:00"
    assert "not inferred market-event timestamps" in active["valid_time_semantics"]
    assert active["decision"]["status"] == "NOT_RECORDED"
    assert active["outcome"]["status"] == "NOT_EVALUATED"
    assert active["source_replay_id"] == report["replay_id"]
    assert active["completeness"] == "PARTIAL_REPLAY_EPISODE"
    assert active["replay_cutoff_interval"]["snapshot_count"] == 2
    assert len(report["snapshots"][1]["evidence_bundle_summary"]) == 2
    assert active["data_available"]["technical_evidence"][0]["node_id"] == "ev_break"
    assert "ev_break" in active["disagreements"]["BULLISH"]["unclassified"]
    assert "ev_break" in active["disagreements"]["BEARISH"]["unclassified"]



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



def test_replay_macro_observation_enters_only_at_first_seen_availability():
    spec = BLS_SERIES["CUSR0000SA0"]
    retrieved_at = datetime(2026, 11, 24, 13, 15, tzinfo=timezone.utc)
    observation = MacroObservation(
        source_id=SOURCE_ID,
        source_name="U.S. Bureau of Labor Statistics — Public Data API v1",
        source_url=API_URL,
        series_id="BLS_CUSR0000SA0",
        series_label=spec["label"],
        observation_date=date(2026, 10, 1),
        value=Decimal("100.0"),
        unit=spec["unit"],
        frequency=spec["frequency"],
        geography="US",
        retrieved_at=retrieved_at,
        available_at=retrieved_at,
        published_at=None,
        availability_basis="FIRST_OBSERVED_BY_SYSTEM",
        temporal_integrity_status="FIRST_SEEN_SNAPSHOT_ONLY",
        epistemic_class="OBSERVATION",
        raw_value="100.0",
        source_record_id="CUSR0000SA0:2026:M10",
    )
    record = observation.to_record()
    record["observation_id"] = stable_observation_id(record)
    record["observation_version_id"] = observation_version_id(record)

    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
        macro_observations=[record],
    )
    assert report["snapshots"][0]["macro_context"]["node_count"] == 0
    assert report["snapshots"][1]["macro_context"]["node_count"] == 1
    assert report["snapshots"][1]["macro_context"]["latest_features"] == []
    empty_macro_report = build_scenario_replay(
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
    assert empty_macro_report["replay_id"] != report["replay_id"]




def test_replay_uses_only_latest_bls_schedule_version_known_by_cutoff():
    def event(event_id: str, reference_period: str, scheduled_at: str, available_at: str, scheduled_local: str):
        version_id = hashlib.sha256(
            f"{event_id}:{scheduled_at}:{available_at}".encode("utf-8")
        ).hexdigest()
        return {
            "schema_version": BLS_EVENT_SCHEMA_VERSION,
            "event_id": event_id,
            "event_version_id": version_id,
            "source_id": BLS_CALENDAR_SOURCE_ID,
            "source_name": "U.S. Bureau of Labor Statistics — Release Schedule",
            "event_code": "BLS_CPI",
            "event_title": "Consumer Price Index",
            "provider": "BLS",
            "reference_period": reference_period,
            "scheduled_local": scheduled_local,
            "scheduled_timezone": "America/New_York",
            "scheduled_at": scheduled_at,
            "schedule_source_url": "https://www.bls.gov/schedule/news_release/cpi.htm",
            "retrieved_at": available_at,
            "available_at": available_at,
            "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
            "epistemic_class": "OBSERVATION",
            "event_status": "SCHEDULED",
            "actual_published_at": None,
            "actual_release_verified": False,
            "notes": ["Schedule only; not proof of actual publication."],
        }

    first = event(
        "BLS_CPI:2026-11", "2026-11",
        "2026-12-10T13:30:00+00:00",
        "2026-11-24T13:15:00+00:00",
        "2026-12-10T08:30:00",
    )
    removed = event(
        "BLS_CPI:2026-12", "2026-12",
        "2027-01-13T13:30:00+00:00",
        "2026-11-24T13:15:00+00:00",
        "2027-01-13T08:30:00",
    )
    revised = event(
        "BLS_CPI:2026-11", "2026-11",
        "2026-12-11T13:30:00+00:00",
        "2026-11-24T13:30:00+00:00",
        "2026-12-11T08:30:00",
    )
    first_snapshot = {
        "release_type": "CPI",
        "retrieved_at": first["retrieved_at"],
        "source_url": BLS_RELEASES["CPI"]["url"],
        "snapshot_file": "snapshot-cpi-first.json",
        "raw_sha256": "a" * 64,
        "events": [first, removed],
    }
    revised_snapshot = {
        "release_type": "CPI",
        "retrieved_at": revised["retrieved_at"],
        "source_url": BLS_RELEASES["CPI"]["url"],
        "snapshot_file": "snapshot-cpi-revised.json",
        "raw_sha256": "b" * 64,
        "events": [revised],
    }
    report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
        release_schedule_snapshots=[first_snapshot, revised_snapshot],
    )
    first_known = report["snapshots"][1]["release_calendar"]
    revised_known = report["snapshots"][2]["release_calendar"]
    assert first_known["event_count"] == 2
    assert first_known["event_ids"] == ["BLS_CPI:2026-11", "BLS_CPI:2026-12"]
    assert revised_known["event_count"] == 1
    assert revised_known["event_ids"] == ["BLS_CPI:2026-11"]
    first_only_report = build_scenario_replay(
        instrument="NAS100",
        timeframe_frames=frames(),
        structure_events={"M15": pd.DataFrame()},
        evidence_graphs={"M15": graph()},
        scenario_definitions=definitions(),
        start_at="2026-11-24T13:00:00Z",
        end_at="2026-11-24T13:30:00Z",
        clock_timeframe="M15",
        release_schedule_snapshots=[first_snapshot],
    )
    assert first_only_report["replay_id"] != report["replay_id"]
    active_episode = report["episodes"][1]
    assert len(active_episode["data_available"]["release_calendar_events"]) == 3
    assert active_episode["context"]["known_release_event_ids_start"] == [
        "BLS_CPI:2026-11", "BLS_CPI:2026-12",
    ]
    assert active_episode["context"]["known_release_event_ids_end"] == [
        "BLS_CPI:2026-11",
    ]
    schedule_versions = active_episode["data_available"]["release_calendar_events"]
    first_version = next(item for item in schedule_versions if item["event_version_id"] == first["event_version_id"])
    revised_version = next(item for item in schedule_versions if item["event_version_id"] == revised["event_version_id"])
    assert first_version["scheduled_at"] == first["scheduled_at"]
    assert revised_version["scheduled_at"] == revised["scheduled_at"]
    assert all(item["actual_published_at"] is None for item in schedule_versions)
    assert all(item["actual_release_verified"] is False for item in schedule_versions)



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
