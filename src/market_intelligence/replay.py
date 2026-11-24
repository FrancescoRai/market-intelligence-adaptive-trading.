"""Causal replay of configured MTF scenarios over archived point-in-time evidence."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd

from .evidence_graph import merge_evidence_graphs
from .evidence_bundle import build_directional_evidence_bundles
from .multi_timeframe import build_multi_timeframe_context
from .scenario_engine import evaluate_scenarios


def _utc(value: str, field: str) -> pd.Timestamp:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty timezone-aware timestamp")
    try:
        timestamp = pd.Timestamp(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be a valid timezone-aware timestamp") from exc
    if timestamp.tzinfo is None:
        raise ValueError(f"{field} must be timezone-aware")
    return timestamp.tz_convert("UTC")


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Replay report is not canonical JSON: {exc}") from exc


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _build_macro_graph_at(
    observations: list[dict[str, Any]],
    *,
    cutoff: str,
) -> dict[str, Any]:
    """Build a separate Treasury/BLS graph using only observations known by cutoff."""
    from .bls_data import SOURCE_ID as BLS_SOURCE_ID
    from .bls_features import build_bls_macro_features
    from .macro_evidence_graph import build_macro_evidence_graph
    from .macro_features import build_treasury_curve_features
    from .treasury_rates import SOURCE_ID as TREASURY_SOURCE_ID

    if not isinstance(observations, list):
        raise ValueError("macro_observations must be a list")
    if not all(isinstance(item, dict) for item in observations):
        raise ValueError("macro observation records must be objects")
    supported_sources = {TREASURY_SOURCE_ID, BLS_SOURCE_ID}
    unknown_sources = {
        item.get("source_id") for item in observations
        if item.get("source_id") not in supported_sources
    }
    if unknown_sources:
        raise ValueError(f"Unsupported macro replay sources: {sorted(str(item) for item in unknown_sources)}")

    treasury_records = [
        item for item in observations if item.get("source_id") == TREASURY_SOURCE_ID
    ]
    bls_records = [
        item for item in observations if item.get("source_id") == BLS_SOURCE_ID
    ]
    treasury_context = build_treasury_curve_features(treasury_records, as_of=cutoff)
    bls_context = build_bls_macro_features(bls_records, as_of=cutoff)

    cutoff_utc = _utc(cutoff, "macro cutoff")
    known_bls_records = [
        item for item in bls_records
        if _utc(item.get("available_at"), "BLS available_at") <= cutoff_utc
    ]
    context = {
        "as_of": cutoff_utc.isoformat(),
        "source_observations": (
            treasury_context["source_observations"] + known_bls_records
        ),
        "features": treasury_context["features"] + bls_context["features"],
    }
    return build_macro_evidence_graph(context)



def _release_calendar_at(
    schedule_snapshots: list[dict[str, Any]],
    *,
    cutoff: str,
) -> dict[str, Any]:
    """Select the latest complete BLS schedule snapshot per release type by cutoff."""
    from .economic_calendar import (
        BLS_RELEASES, SCHEMA_VERSION, SOURCE_ID as BLS_CALENDAR_SOURCE_ID,
    )

    if not isinstance(schedule_snapshots, list):
        raise ValueError("release_schedule_snapshots must be a list")
    cutoff_utc = _utc(cutoff, "release calendar cutoff")
    latest_by_type: dict[str, dict[str, Any]] = {}
    latest_retrieval: dict[str, pd.Timestamp] = {}
    for snapshot in schedule_snapshots:
        if not isinstance(snapshot, dict):
            raise ValueError("BLS schedule snapshot records must be objects")
        release_type = snapshot.get("release_type")
        if release_type not in BLS_RELEASES:
            raise ValueError("Unsupported BLS release schedule type")
        retrieved_at = _utc(snapshot.get("retrieved_at"), "schedule snapshot retrieved_at")
        if snapshot.get("source_url") != BLS_RELEASES[release_type]["url"]:
            raise ValueError("BLS schedule snapshot source URL mismatch")
        raw_hash = snapshot.get("raw_sha256")
        if not isinstance(raw_hash, str) or len(raw_hash) != 64:
            raise ValueError("BLS schedule snapshot raw hash is invalid")
        snapshot_file = snapshot.get("snapshot_file")
        if not isinstance(snapshot_file, str) or not snapshot_file:
            raise ValueError("BLS schedule snapshot filename is required")
        events = snapshot.get("events")
        if not isinstance(events, list) or not events:
            raise ValueError("BLS schedule snapshot must contain events")
        if retrieved_at > cutoff_utc:
            continue
        previous = latest_retrieval.get(release_type)
        if previous is None or retrieved_at > previous:
            latest_by_type[release_type] = snapshot
            latest_retrieval[release_type] = retrieved_at
        elif retrieved_at == previous:
            if latest_by_type[release_type].get("raw_sha256") != raw_hash:
                raise ValueError("Conflicting BLS schedule snapshots share retrieved_at")

    selected_events = []
    selected_snapshot_metadata = []
    for release_type, snapshot in sorted(latest_by_type.items()):
        retrieved_at = _utc(snapshot["retrieved_at"], "schedule snapshot retrieved_at")
        spec = BLS_RELEASES[release_type]
        selected_snapshot_metadata.append({
            "release_type": release_type,
            "retrieved_at": retrieved_at.isoformat(),
            "snapshot_file": snapshot["snapshot_file"],
            "raw_sha256": snapshot["raw_sha256"],
        })
        seen_event_ids = set()
        for event in snapshot["events"]:
            if not isinstance(event, dict):
                raise ValueError("BLS schedule events must be objects")
            if (
                event.get("schema_version") != SCHEMA_VERSION
                or event.get("source_id") != BLS_CALENDAR_SOURCE_ID
                or event.get("schedule_source_url") != spec["url"]
            ):
                raise ValueError("BLS schedule event schema or source mismatch")
            event_id = event.get("event_id")
            event_version_id = event.get("event_version_id")
            scheduled_at = event.get("scheduled_at")
            available_at = _utc(event.get("available_at"), "release event available_at")
            event_retrieved_at = _utc(event.get("retrieved_at"), "release event retrieved_at")
            if not all(isinstance(value, str) and value.strip() for value in (
                event_id, event_version_id, scheduled_at,
            )):
                raise ValueError("BLS release event identity and scheduled_at are required")
            _utc(scheduled_at, "release event scheduled_at")
            if available_at != retrieved_at or retrieved_at != event_retrieved_at:
                raise ValueError("BLS schedule event first-seen timestamps mismatch snapshot")
            if available_at > cutoff_utc:
                raise ValueError("BLS schedule snapshot contains an event after cutoff")
            if (
                event.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM"
                or event.get("epistemic_class") != "OBSERVATION"
                or event.get("event_status") != "SCHEDULED"
                or event.get("event_code") != spec["event_code"]
            ):
                raise ValueError("BLS schedule event semantics mismatch")
            reference_period = event.get("reference_period")
            if not isinstance(reference_period, str) or event_id != f"{spec['event_code']}:{reference_period}":
                raise ValueError("BLS schedule event identity does not match its reference period")
            expected_version = hashlib.sha256(
                f"{event_id}:{scheduled_at}:{event.get('available_at')}".encode("utf-8")
            ).hexdigest()
            if event_version_id != expected_version:
                raise ValueError("BLS release event version identity mismatch")
            actual_verified = event.get("actual_release_verified")
            actual_published_at = event.get("actual_published_at")
            if actual_verified is not False or actual_published_at is not None:
                raise ValueError("Schedule adapter cannot claim verified actual publication")
            if event_id in seen_event_ids:
                raise ValueError(f"Duplicate BLS schedule event ID in snapshot: {event_id}")
            seen_event_ids.add(event_id)
            selected_events.append(dict(event))

    selected_events.sort(key=lambda item: (item["scheduled_at"], item["event_id"]))
    upcoming = [
        item for item in selected_events
        if _utc(item["scheduled_at"], "scheduled_at") >= cutoff_utc
    ]
    digest = _sha256(_canonical({
        "snapshots": selected_snapshot_metadata,
        "events": selected_events,
    }))
    return {
        "schema_version": "bls-release-calendar-context/0.1.0",
        "status": "AVAILABLE" if selected_snapshot_metadata else "INSUFFICIENT_DATA",
        "as_of": cutoff_utc.isoformat(),
        "snapshot_count": len(selected_snapshot_metadata),
        "event_count": len(selected_events),
        "upcoming_event_count": len(upcoming),
        "sha256": digest,
        "snapshot_metadata": selected_snapshot_metadata,
        "event_ids": [item["event_id"] for item in selected_events],
        "upcoming_event_ids": [item["event_id"] for item in upcoming],
        "events": selected_events,
        "upcoming_events": upcoming,
        "limitations": [
            "Each release type uses the latest complete schedule snapshot known by the cutoff.",
            "Scheduled timestamps are planned release times, not proof of actual publication.",
            "No actual release timestamp is inferred from scheduled_at or elapsed time.",
            "Only the allowlisted BLS CPI and Employment Situation schedules are represented.",
        ],
    }



def _macro_graph_summary(graph: dict[str, Any]) -> dict[str, Any]:
    """Keep replay artifacts compact while retaining a reproducible graph identity."""
    features = [
        node for node in graph["nodes"]
        if node.get("node_type") == "MACRO_FEATURE"
    ]
    latest_by_name: dict[str, dict[str, Any]] = {}
    for node in features:
        payload = node.get("payload", {})
        name = payload.get("feature_name")
        if not isinstance(name, str):
            continue
        previous = latest_by_name.get(name)
        if previous is None or (
            node["event_time"], node["available_at"]
        ) > (
            previous["observation_date"], previous["available_at"]
        ):
            latest_by_name[name] = {
                "feature_name": name,
                "observation_date": node["event_time"],
                "available_at": node["available_at"],
                "value": payload.get("value"),
                "unit": payload.get("unit"),
                "formula": payload.get("formula"),
                "derived_from_observation_ids": payload.get(
                    "derived_from_observation_ids", []
                ),
            }
    return {
        "schema_version": graph["schema_version"],
        "scope": graph["scope"],
        "as_of": graph["as_of"],
        "node_count": graph["node_count"],
        "edge_count": graph["edge_count"],
        "node_ids": [node["node_id"] for node in graph["nodes"]],
        "sha256": _sha256(_canonical(graph)),
        "source_coverage": graph["source_coverage"],
        "latest_features": sorted(
            latest_by_name.values(), key=lambda item: item["feature_name"]
        ),
        "relationship_policy": graph["relationship_policy"],
    }




def _compact_evidence_bundle_summary(bundles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep per-cutoff disagreement IDs compact; full metadata is stored once per episode."""
    summary = []
    for bundle in bundles:
        evidence = bundle.get("evidence", {})
        summary.append({
            "bundle_id": bundle.get("bundle_id"),
            "hypothesis": bundle.get("hypothesis"),
            "status": bundle.get("status"),
            "coverage": bundle.get("coverage"),
            "counts": bundle.get("counts"),
            "evidence_node_ids": {
                group: [
                    item["node_id"] for item in evidence.get(group, [])
                    if isinstance(item, dict) and isinstance(item.get("node_id"), str)
                ]
                for group in ("supporting", "contrary", "neutral", "unclassified")
            },
        })
    return summary




def _compact_release_calendar_summary(calendar: dict[str, Any]) -> dict[str, Any]:
    """Avoid repeating full schedule rows at every intraday replay cutoff."""
    return {
        key: value for key, value in calendar.items()
        if key not in {"events", "upcoming_events"}
    }



def _episode_analysis(scenario: dict[str, Any]) -> dict[str, Any]:
    return {
        "coverage": scenario.get("coverage"),
        "trigger_evaluations": scenario.get("trigger_evaluations", []),
        "invalidation_evaluations": scenario.get("invalidation_evaluations", []),
        "trigger_definitions": scenario.get("trigger_definitions", []),
        "invalidation_definitions": scenario.get("invalidation_definitions", []),
    }


def build_replay_episodes(
    instrument: str,
    replay_id: str,
    snapshots: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Derive deterministic, explicitly partial episodes from contiguous scenario states."""
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("Episode instrument is required")
    if not isinstance(replay_id, str) or not replay_id.strip():
        raise ValueError("Episode source replay_id is required")
    if not isinstance(snapshots, list):
        raise ValueError("Replay snapshots must be a list")
    scenario_ids = sorted({
        scenario.get("scenario_id")
        for snapshot in snapshots
        for scenario in snapshot.get("scenarios", [])
        if isinstance(scenario, dict) and isinstance(scenario.get("scenario_id"), str)
    })
    episodes: list[dict[str, Any]] = []

    def close_segment(scenario_id: str, segment: list[tuple[dict, dict]]) -> None:
        if not segment:
            return
        first_snapshot, first_scenario = segment[0]
        last_snapshot, last_scenario = segment[-1]
        status = first_scenario.get("status")
        technical_node_ids: set[str] = set()
        macro_node_ids: set[str] = set()
        available_timeframes: set[str] = set()
        technical_evidence_records: dict[str, dict[str, Any]] = {}
        release_event_records: dict[str, dict[str, Any]] = {}
        disagreement_ids = {
            hypothesis: {
                group: set() for group in (
                    "supporting", "contrary", "neutral", "unclassified",
                )
            }
            for hypothesis in ("BULLISH", "BEARISH")
        }
        for snapshot, _scenario in segment:
            technical_node_ids.update(
                snapshot.get("evidence_graph", {}).get("node_ids", [])
            )
            macro_node_ids.update(
                snapshot.get("macro_context", {}).get("node_ids", [])
            )
            available_timeframes.update(snapshot.get("available_timeframes", []))
            for event in snapshot.get("release_calendar", {}).get("events", []):
                if isinstance(event, dict) and isinstance(event.get("event_version_id"), str):
                    release_event_records[event["event_version_id"]] = dict(event)
            for bundle in snapshot.get("evidence_bundles", []):
                hypothesis = bundle.get("hypothesis")
                if hypothesis not in disagreement_ids:
                    continue
                evidence = bundle.get("evidence", {})
                for group in disagreement_ids[hypothesis]:
                    for item in evidence.get(group, []):
                        if not isinstance(item, dict) or not isinstance(item.get("node_id"), str):
                            continue
                        disagreement_ids[hypothesis][group].add(item["node_id"])
                        technical_evidence_records[item["node_id"]] = dict(item)

        disagreement_summary = {
            hypothesis: {
                group: sorted(node_ids)
                for group, node_ids in groups.items()
            }
            for hypothesis, groups in disagreement_ids.items()
        }
        scenario_definition = {
            "title": first_scenario.get("title"),
            "hypothesis": first_scenario.get("hypothesis"),
            "timeframe": first_scenario.get("timeframe"),
            "timeframes": first_scenario.get("timeframes", []),
            "horizon_minutes": first_scenario.get("horizon_minutes"),
            "required_sources": first_scenario.get("required_sources", []),
        }
        identity = {
            "instrument": instrument,
            "source_replay_id": replay_id,
            "scenario_id": scenario_id,
            "status": status,
            "start_at": first_snapshot["as_of"],
            "end_at": last_snapshot["as_of"],
            "snapshot_count": len(segment),
            "technical_node_ids": sorted(technical_node_ids),
            "macro_node_ids": sorted(macro_node_ids),
        }
        episode_id = "ep_" + _sha256(_canonical(identity))[:32]
        first_macro = first_snapshot.get("macro_context", {})
        last_macro = last_snapshot.get("macro_context", {})
        first_calendar = first_snapshot.get("release_calendar", {})
        last_calendar = last_snapshot.get("release_calendar", {})
        episodes.append({
            "schema_version": "replay-episode/0.1.0",
            "episode_id": episode_id,
            "completeness": "PARTIAL_REPLAY_EPISODE",
            "instrument": instrument,
            "scenario_id": scenario_id,
            "scenario_status": status,
            "hypothesis": first_scenario.get("hypothesis"),
            "scenario": {
                **scenario_definition,
                "status": status,
            },
            "analysis": {
                "start": _episode_analysis(first_scenario),
                "end": _episode_analysis(last_scenario),
            },
            "data_available": {
                "technical_evidence": [
                    technical_evidence_records[key]
                    for key in sorted(technical_evidence_records)
                ],
                "macro_evidence_node_ids": sorted(macro_node_ids),
                "release_calendar_events": [
                    release_event_records[key]
                    for key in sorted(release_event_records)
                ],
                "macro_feature_dependencies_start": [
                    dependency
                    for feature in first_macro.get("latest_features", [])
                    for dependency in feature.get("derived_from_observation_ids", [])
                ],
                "macro_feature_dependencies_end": [
                    dependency
                    for feature in last_macro.get("latest_features", [])
                    for dependency in feature.get("derived_from_observation_ids", [])
                ],
            },
            "replay_cutoff_interval": {
                "start_at": first_snapshot["as_of"],
                "end_at": last_snapshot["as_of"],
                "snapshot_count": len(segment),
                "cutoff_times": [snapshot["as_of"] for snapshot, _ in segment],
            },
            "valid_time_semantics": (
                "Market event_time remains attached to each evidence record; episode boundaries "
                "are replay cutoffs, not inferred market-event timestamps."
            ),
            "transaction_time_semantics": (
                "Each cutoff represents what the replay could know at that time. "
                "Original source available_at/retrieved_at values remain in the "
                "source archives and are not replaced by replay generation time."
            ),
            "context": {
                "available_timeframes": sorted(available_timeframes),
                "technical_evidence_node_ids": sorted(technical_node_ids),
                "macro_evidence_node_ids": sorted(macro_node_ids),
                "macro_graph_sha256_start": first_macro.get("sha256"),
                "macro_graph_sha256_end": last_macro.get("sha256"),
                "macro_latest_features_start": first_macro.get("latest_features", []),
                "macro_latest_features_end": last_macro.get("latest_features", []),
                "release_calendar_sha256_start": first_calendar.get("sha256"),
                "release_calendar_sha256_end": last_calendar.get("sha256"),
                "known_release_event_ids_start": first_calendar.get("event_ids", []),
                "known_release_event_ids_end": last_calendar.get("event_ids", []),
                "upcoming_release_event_ids_start": first_calendar.get("upcoming_event_ids", []),
                "upcoming_release_event_ids_end": last_calendar.get("upcoming_event_ids", []),
            },
            "disagreements": disagreement_summary,
            "decision": {
                "status": "NOT_RECORDED",
                "reason": "Scenario replay does not record a human or automated trading decision.",
            },
            "outcome": {
                "status": "NOT_EVALUATED",
                "reason": "Scenario-state replay is not a trade/P&L outcome evaluation.",
            },
            "review": {"status": "NOT_RECORDED"},
            "limitations": [
                "This is a partial replay episode, not a complete decision/trade case.",
                "No trade, no-trade decision, execution, P&L or human review is inferred.",
                "Evidence categories preserve explicit source direction only; counts are not votes.",
            ],
        })

    for scenario_id in scenario_ids:
        segment: list[tuple[dict, dict]] = []
        current_status = None
        for snapshot in snapshots:
            scenario = next(
                (
                    item for item in snapshot.get("scenarios", [])
                    if item.get("scenario_id") == scenario_id
                ),
                None,
            )
            if scenario is None:
                close_segment(scenario_id, segment)
                segment = []
                current_status = None
                continue
            status = scenario.get("status")
            if segment and status != current_status:
                close_segment(scenario_id, segment)
                segment = []
            segment.append((snapshot, scenario))
            current_status = status
        close_segment(scenario_id, segment)

    episodes.sort(key=lambda item: (
        item["replay_cutoff_interval"]["start_at"], item["scenario_id"], item["episode_id"]
    ))
    return episodes


def build_scenario_replay(
    *,
    instrument: str,
    timeframe_frames: dict[str, pd.DataFrame],
    structure_events: dict[str, pd.DataFrame],
    evidence_graphs: dict[str, dict],
    scenario_definitions: list[dict],
    start_at: str,
    end_at: str,
    clock_timeframe: str,
    step_bars: int = 1,
    max_snapshots: int = 2000,
    input_hashes: dict[str, str] | None = None,
    macro_observations: list[dict[str, Any]] | None = None,
    release_schedule_snapshots: list[dict[str, Any]] | None = None,
) -> dict:
    """Replay scenarios at closed-bar availability times without future graph nodes."""
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("Replay instrument is required")
    start = _utc(start_at, "start_at")
    end = _utc(end_at, "end_at")
    if end <= start:
        raise ValueError("end_at must be later than start_at")
    clock_tf = clock_timeframe.strip().upper()
    if clock_tf not in timeframe_frames:
        raise ValueError(f"Clock timeframe {clock_tf} is not available")
    if not isinstance(step_bars, int) or isinstance(step_bars, bool) or step_bars < 1:
        raise ValueError("step_bars must be a positive integer")
    if not isinstance(max_snapshots, int) or isinstance(max_snapshots, bool) or max_snapshots < 1:
        raise ValueError("max_snapshots must be a positive integer")
    if not scenario_definitions:
        raise ValueError("Causal replay requires at least one scenario definition")
    if macro_observations is not None and not isinstance(macro_observations, list):
        raise ValueError("macro_observations must be a list when supplied")
    if release_schedule_snapshots is not None and not isinstance(release_schedule_snapshots, list):
        raise ValueError("release_schedule_snapshots must be a list when supplied")
    if set(timeframe_frames) != set(evidence_graphs):
        missing = sorted(set(timeframe_frames).difference(evidence_graphs))
        extra = sorted(set(evidence_graphs).difference(timeframe_frames))
        raise ValueError(
            f"Timeframe archive/graph sets differ; missing graphs={missing}, extra graphs={extra}"
        )

    clock = timeframe_frames[clock_tf]
    if "time" not in clock.columns:
        raise ValueError(f"{clock_tf}: clock archive requires time column")
    clock_times = []
    for value in clock["time"]:
        timestamp = pd.Timestamp(value)
        if timestamp.tzinfo is None:
            raise ValueError("Clock archive timestamps must be timezone-aware")
        clock_times.append(timestamp.tz_convert("UTC"))
    ordered = pd.Series(pd.to_datetime(clock_times, utc=True)).sort_values().reset_index(drop=True)
    if ordered.duplicated().any():
        raise ValueError("Clock archive contains duplicate timestamps")
    availability = ordered.shift(-1)
    timeline = availability.loc[
        availability.notna() & (availability >= start) & (availability <= end)
    ].drop_duplicates().iloc[::step_bars]
    if timeline.empty:
        raise ValueError("No closed-bar availability timestamps fall within the replay window")
    if len(timeline) > max_snapshots:
        raise ValueError(
            f"Replay requires {len(timeline)} snapshots, exceeding max_snapshots={max_snapshots}"
        )

    snapshots = []
    status_counts: dict[str, dict[str, int]] = {}
    for cutoff in timeline:
        cutoff_iso = cutoff.isoformat()
        context = build_multi_timeframe_context(
            timeframe_frames, as_of=cutoff_iso, structure_events=structure_events,
        )
        graph = merge_evidence_graphs(
            evidence_graphs, as_of=context["as_of"], instrument=instrument,
        )
        scenarios = evaluate_scenarios(graph, scenario_definitions)
        evidence_bundles = build_directional_evidence_bundles(
            graph,
            required_sources=(
                "swing_points", "structure_events", "fair_value_gaps",
                "fvg_interactions", "liquidity_pools",
                "liquidity_state_events", "reference_levels",
            ),
        )
        macro_graph = (
            _build_macro_graph_at(macro_observations, cutoff=cutoff_iso)
            if macro_observations is not None else None
        )
        release_calendar = (
            _release_calendar_at(release_schedule_snapshots, cutoff=cutoff_iso)
            if release_schedule_snapshots is not None else None
        )
        for scenario in scenarios:
            scenario_counts = status_counts.setdefault(scenario["scenario_id"], {})
            scenario_counts[scenario["status"]] = scenario_counts.get(scenario["status"], 0) + 1
        snapshots.append({
            "as_of": context["as_of"],
            "alignment": context["alignment"],
            "available_timeframes": sorted(
                timeframe for timeframe, state in context["timeframes"].items()
                if state.get("status") == "AVAILABLE"
            ),
            "evidence_graph": {
                "node_count": graph["node_count"],
                "edge_count": graph["edge_count"],
                "node_ids": [node["node_id"] for node in graph["nodes"]],
                "sha256": _sha256(_canonical(graph)),
            },
            "macro_context": (
                _macro_graph_summary(macro_graph) if macro_graph is not None else {
                    "status": "NOT_INCLUDED",
                    "reason": "No macro archive was supplied to this replay.",
                }
            ),
            "release_calendar": (
                release_calendar if release_calendar is not None else {
                    "status": "NOT_INCLUDED",
                    "reason": "No BLS release calendar archive was supplied to this replay.",
                }
            ),
            "evidence_bundles": evidence_bundles,
            "scenarios": scenarios,
        })

    replay_parameters = {
        "instrument": instrument,
        "start_at": start.isoformat(),
        "end_at": end.isoformat(),
        "clock_timeframe": clock_tf,
        "step_bars": step_bars,
        "scenario_definitions_sha256": _sha256(_canonical(scenario_definitions)),
        "input_hashes": dict(sorted((input_hashes or {}).items())),
        "macro_observations_included": macro_observations is not None,
        "macro_observations_sha256": (
            _sha256(_canonical(macro_observations))
            if macro_observations is not None else None
        ),
        "release_calendar_included": release_schedule_snapshots is not None,
        "release_schedule_snapshots_sha256": (
            _sha256(_canonical(release_schedule_snapshots))
            if release_schedule_snapshots is not None else None
        ),
    }
    replay_id = "rp_" + _sha256(_canonical(replay_parameters))[:32]
    episodes = build_replay_episodes(instrument, replay_id, snapshots)
    for snapshot in snapshots:
        snapshot["evidence_bundle_summary"] = _compact_evidence_bundle_summary(
            snapshot.pop("evidence_bundles", [])
        )
        if isinstance(snapshot.get("release_calendar"), dict):
            snapshot["release_calendar"] = _compact_release_calendar_summary(
                snapshot["release_calendar"]
            )
    for episode in episodes:
        episode["source_replay_id"] = replay_id
    return {
        "schema_version": "scenario-replay/0.1.0",
        "replay_id": replay_id,
        "method": "POINT_IN_TIME_GRAPH_CUTOFF_NO_LOOKAHEAD",
        "parameters": replay_parameters,
        "snapshot_count": len(snapshots),
        "episode_count": len(episodes),
        "episodes": episodes,
        "scenario_status_counts": status_counts,
        "snapshots": snapshots,
        "limitations": [
            "Replay uses archived evidence graph nodes and their stored available_at semantics.",
            "It does not re-fetch or reconstruct missing historical source vintages.",
            "Treasury/BLS observations use first-seen system availability; original release timestamps and unavailable historical vintages are not reconstructed.",
            "Macro context remains a separate evidence graph; it is not merged into technical evidence or interpreted directionally.",
            "BLS release calendar records are scheduled events; actual publication is never inferred from the scheduled time.",
            "Scenario status is not a trade, order, P&L or profitability result.",
            "No majority voting, probability, score or edge is calculated.",
        ],
    }


def write_replay_report(report: dict, path: str | Path) -> Path:
    """Write an immutable replay report; identical retries are idempotent."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    content = _canonical(report) + b"\n"
    try:
        with target.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        try:
            existing = target.read_bytes()
        except OSError as exc:
            raise ValueError(f"Cannot read existing replay report: {exc}") from exc
        if existing == content:
            return target
        raise ValueError(f"Replay report already exists with different content: {target}")
    except OSError as exc:
        raise ValueError(f"Cannot persist replay report: {exc}") from exc
    return target
