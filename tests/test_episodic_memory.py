from __future__ import annotations

import hashlib
import json

import pytest

from market_intelligence.episodic_memory import search_replay_episodes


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
