"""Exact retrieval of partial replay episodes from immutable local replay reports.

This is the first relational retrieval slice for HIME. It does not perform
vector search, similarity ranking, trading decisions, or outcome inference.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any


QUERY_SCHEMA_VERSION = "episodic-memory-query/0.1.0"
REPLAY_SCHEMA_VERSION = "scenario-replay/0.1.0"
EPISODE_SCHEMA_VERSION = "replay-episode/0.1.0"


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Replay metadata is not canonical JSON: {exc}") from exc


def _aware_utc(value: str | None, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def search_replay_episodes(
    root: str | Path,
    *,
    instrument: str,
    scenario_id: str | None = None,
    status: str | None = None,
    hypothesis: str | None = None,
    start_at: str | None = None,
    end_at: str | None = None,
    limit: int = 50,
    decision_root: str | Path | None = None,
    forecast_root: str | Path | None = None,
) -> dict[str, Any]:
    """Search replay episodes using exact filters and replay cutoff intervals."""
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument is required")
    if scenario_id is not None and (not isinstance(scenario_id, str) or not scenario_id.strip()):
        raise ValueError("scenario_id must be a non-empty string when supplied")
    if status is not None and (not isinstance(status, str) or not status.strip()):
        raise ValueError("status must be a non-empty string when supplied")
    if hypothesis is not None and (
        not isinstance(hypothesis, str)
        or hypothesis.strip().upper() not in {"BULLISH", "BEARISH", "NEUTRAL"}
    ):
        raise ValueError("hypothesis must be BULLISH, BEARISH or NEUTRAL")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1 or limit > 1000:
        raise ValueError("limit must be an integer between 1 and 1000")

    lower = _aware_utc(start_at, "start_at") if start_at is not None else None
    upper = _aware_utc(end_at, "end_at") if end_at is not None else None
    if lower is not None and upper is not None and upper < lower:
        raise ValueError("end_at must not precede start_at")

    archive = Path(root)
    if archive.is_symlink():
        raise ValueError("Replay memory root cannot be a symlink")
    if not archive.exists():
        reports = []
        archive_resolved = None
    else:
        if not archive.is_dir():
            raise ValueError("Replay memory root must be a directory")
        archive_resolved = archive.resolve()
        reports = sorted(archive.rglob("*.json"))

    normalized_instrument = instrument.strip().upper()
    normalized_scenario_id = scenario_id.strip() if scenario_id is not None else None
    normalized_status = status.strip().upper() if status is not None else None
    normalized_hypothesis = hypothesis.strip().upper() if hypothesis is not None else None
    matches = []

    for report_path in reports:
        if report_path.is_symlink():
            raise ValueError(f"Replay report cannot be a symlink: {report_path}")
        resolved = report_path.resolve()
        if archive_resolved is None or not resolved.is_relative_to(archive_resolved):
            raise ValueError(f"Replay report escapes archive root: {report_path}")
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot read replay report {report_path}: {exc}") from exc
        if not isinstance(report, dict) or report.get("schema_version") != REPLAY_SCHEMA_VERSION:
            continue
        replay_id = report.get("replay_id")
        parameters = report.get("parameters")
        episodes = report.get("episodes")
        if not isinstance(replay_id, str) or not isinstance(parameters, dict) or not isinstance(episodes, list):
            raise ValueError(f"Malformed replay report: {report_path}")
        expected_replay_id = "rp_" + hashlib.sha256(_canonical(parameters)).hexdigest()[:32]
        if replay_id != expected_replay_id:
            raise ValueError(f"Replay parameter identity mismatch: {report_path}")

        for episode in episodes:
            if not isinstance(episode, dict) or episode.get("schema_version") != EPISODE_SCHEMA_VERSION:
                raise ValueError(f"Malformed replay episode in {report_path}")
            if episode.get("source_replay_id") != replay_id:
                raise ValueError(f"Episode/replay identity mismatch in {report_path}")
            if str(episode.get("instrument", "")).strip().upper() != normalized_instrument:
                continue
            if normalized_scenario_id is not None and episode.get("scenario_id") != normalized_scenario_id:
                continue
            if normalized_status is not None and episode.get("scenario_status") != normalized_status:
                continue
            if normalized_hypothesis is not None and episode.get("hypothesis") != normalized_hypothesis:
                continue

            interval = episode.get("replay_cutoff_interval")
            if not isinstance(interval, dict):
                raise ValueError(f"Episode replay cutoff interval missing: {report_path}")
            episode_start = _aware_utc(interval.get("start_at"), "episode start_at")
            episode_end = _aware_utc(interval.get("end_at"), "episode end_at")
            if episode_end < episode_start:
                raise ValueError(f"Episode replay cutoff interval is inverted: {report_path}")
            if lower is not None and episode_end < lower:
                continue
            if upper is not None and episode_start > upper:
                continue

            match = {
                "replay_id": replay_id,
                "replay_file": report_path.relative_to(archive).as_posix(),
                "integrity_status": "REPLAY_PARAMETER_ID_MATCHED_CONTENT_NOT_AUTHENTICATED",
                "episode": episode,
            }
            if decision_root is not None:
                from .decision_memory import link_decisions_to_episode

                match["decision_memory_linkage"] = link_decisions_to_episode(
                    decision_root, episode, forecast_root=forecast_root
                )
            else:
                match["decision_memory_linkage"] = {
                    "status": "NOT_QUERIED",
                    "reason": "No Decision Memory root was supplied to this search.",
                }
            matches.append(match)

    matches.sort(
        key=lambda item: (
            item["episode"]["replay_cutoff_interval"]["end_at"],
            item["replay_id"],
            item["episode"]["episode_id"],
        ),
        reverse=True,
    )
    selected = matches[:limit]
    return {
        "schema_version": QUERY_SCHEMA_VERSION,
        "query": {
            "instrument": normalized_instrument,
            "scenario_id": normalized_scenario_id,
            "status": normalized_status,
            "hypothesis": normalized_hypothesis,
            "start_at": lower.isoformat() if lower else None,
            "end_at": upper.isoformat() if upper else None,
            "limit": limit,
            "match_mode": "EXACT_FILTERS_NO_SIMILARITY_RANKING",
            "decision_memory_linkage_included": decision_root is not None,
        },
        "result_count": len(selected),
        "total_matches_before_limit": len(matches),
        "episodes": selected,
        "limitations": [
            "Only partial replay episodes are searchable; decision, outcome and review may be absent.",
            "Search uses exact filters, not vector similarity or predictive analogy.",
            "Replay parameter identity is checked, but report file contents are not cryptographically authenticated.",
            "A matching historical episode is descriptive context, not a forecast or trade recommendation.",
        ],
    }
