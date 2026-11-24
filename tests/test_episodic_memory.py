from __future__ import annotations

import hashlib
import json

import pytest

from market_intelligence.episodic_memory import search_replay_episodes
from market_intelligence.decision_memory import (
    record_decision,
    record_no_trade_session,
)


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def replay_report():
    parameters = {"instrument": "NAS100", "source": "unit-test"}
    replay_id = "rp_" + hashlib.sha256(canonical(parameters)).hexdigest()[:32]
    return {
        "schema_version": "scenario-replay/0.1.0",
        "replay_id": replay_id,
        "parameters": parameters,
        "episodes": [
            {
                "schema_version": "replay-episode/0.1.0",
                "episode_id": "ep_waiting",
                "source_replay_id": replay_id,
                "instrument": "NAS100",
                "scenario_id": "amd_distribution",
                "scenario_status": "WAITING",
                "hypothesis": "BEARISH",
                "replay_cutoff_interval": {
                    "start_at": "2026-11-24T12:00:00+00:00",
                    "end_at": "2026-11-24T12:15:00+00:00",
                },
                "completeness": "PARTIAL_REPLAY_EPISODE",
            },
            {
                "schema_version": "replay-episode/0.1.0",
                "episode_id": "ep_active",
                "source_replay_id": replay_id,
                "instrument": "NAS100",
                "scenario_id": "amd_distribution",
                "scenario_status": "ACTIVE",
                "hypothesis": "BEARISH",
                "replay_cutoff_interval": {
                    "start_at": "2026-11-24T12:30:00+00:00",
                    "end_at": "2026-11-24T13:00:00+00:00",
                },
                "completeness": "PARTIAL_REPLAY_EPISODE",
            },
        ],
    }


def test_search_replay_episodes_uses_exact_filters_and_cutoff_overlap(tmp_path):
    report = replay_report()
    folder = tmp_path / "NAS100"
    folder.mkdir()
    (folder / f"{report['replay_id']}.json").write_text(
        json.dumps(report), encoding="utf-8"
    )

    result = search_replay_episodes(
        tmp_path,
        instrument="nas100",
        scenario_id="amd_distribution",
        status="active",
        hypothesis="BEARISH",
        start_at="2026-11-24T12:45:00Z",
        end_at="2026-11-24T13:30:00Z",
    )

    assert result["result_count"] == 1
    assert result["episodes"][0]["episode"]["episode_id"] == "ep_active"
    assert result["episodes"][0]["integrity_status"] == (
        "REPLAY_PARAMETER_ID_MATCHED_CONTENT_NOT_AUTHENTICATED"
    )
    assert result["query"]["match_mode"] == "EXACT_FILTERS_NO_SIMILARITY_RANKING"



def test_replay_episode_search_links_exact_decisions_and_no_trade_sessions(tmp_path):
    report = replay_report()
    folder = tmp_path / "NAS100"
    folder.mkdir()
    (folder / f"{report['replay_id']}.json").write_text(
        json.dumps(report), encoding="utf-8"
    )
    record_decision(tmp_path, {
        "decision_id": "dec_episode_link",
        "instrument": "NAS100",
        "decision_at": "2026-11-24T12:45:00Z",
        "recorded_at": "2026-11-24T12:45:05Z",
        "information_cutoff": "2026-11-24T12:44:00Z",
        "actor": {"type": "HUMAN", "id": "operator"},
        "decision_type": "NO_TRADE",
        "rationale": "The replayed scenario was not actionable for the operator.",
        "scenario_refs": [{"scenario_id": "amd_distribution", "status": "ACTIVE"}],
        "forecast_refs": [],
        "analysis_refs": [],
        "evidence_refs": [],
        "disagreements": {},
        "risk_assessment": {"status": "NOT_ASSESSED"},
        "authorization": {"status": "NOT_REQUESTED"},
        "context_refs": {"replay_id": report["replay_id"]},
    })
    record_no_trade_session(tmp_path, {
        "session_id": "session_episode_link",
        "instrument": "NAS100",
        "session_start_at": "2026-11-24T12:30:00Z",
        "session_end_at": "2026-11-24T13:00:00Z",
        "recorded_at": "2026-11-24T13:00:05Z",
        "session_result": "NO_TRADE_DECLARED",
        "closure_reason": "No operation was declared during the session.",
        "decision_ids": ["dec_episode_link"],
        "execution_verification": {"status": "NOT_VERIFIED", "evidence_refs": []},
    })

    result = search_replay_episodes(
        tmp_path,
        instrument="NAS100",
        scenario_id="amd_distribution",
        status="ACTIVE",
        decision_root=tmp_path,
    )
    linkage = result["episodes"][0]["decision_memory_linkage"]
    assert linkage["status"] == "LINKED"
    assert linkage["decision_count"] == 1
    assert linkage["decisions"][0]["decision_id"] == "dec_episode_link"
    assert linkage["no_trade_session_count"] == 1
    assert linkage["no_trade_sessions"][0]["execution_verification"]["status"] == "NOT_VERIFIED"



def test_search_replay_episodes_returns_empty_for_unmatched_exact_filter(tmp_path):
    report = replay_report()
    folder = tmp_path / "NAS100"
    folder.mkdir()
    (folder / f"{report['replay_id']}.json").write_text(
        json.dumps(report), encoding="utf-8"
    )

    result = search_replay_episodes(
        tmp_path, instrument="NAS100", status="INVALIDATED"
    )

    assert result["result_count"] == 0
    assert result["total_matches_before_limit"] == 0


def test_search_replay_episodes_rejects_naive_time_and_tampered_replay_identity(tmp_path):
    with pytest.raises(ValueError, match="timezone-aware"):
        search_replay_episodes(
            tmp_path, instrument="NAS100", start_at="2026-11-24T12:00:00"
        )

    report = replay_report()
    report["replay_id"] = "rp_tampered"
    folder = tmp_path / "NAS100"
    folder.mkdir()
    (folder / "tampered.json").write_text(json.dumps(report), encoding="utf-8")

    with pytest.raises(ValueError, match="parameter identity mismatch"):
        search_replay_episodes(tmp_path, instrument="NAS100")
