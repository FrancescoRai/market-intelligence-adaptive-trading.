"""Causal replay of configured MTF scenarios over archived point-in-time evidence."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd

from .evidence_graph import merge_evidence_graphs
from .multi_timeframe import build_multi_timeframe_context
from .scenario_engine import evaluate_scenarios


def _utc(value: str, field: str) -> pd.Timestamp:
    timestamp = pd.Timestamp(value)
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
    }
    replay_id = "rp_" + _sha256(_canonical(replay_parameters))[:32]
    return {
        "schema_version": "scenario-replay/0.1.0",
        "replay_id": replay_id,
        "method": "POINT_IN_TIME_GRAPH_CUTOFF_NO_LOOKAHEAD",
        "parameters": replay_parameters,
        "snapshot_count": len(snapshots),
        "scenario_status_counts": status_counts,
        "snapshots": snapshots,
        "limitations": [
            "Replay uses archived evidence graph nodes and their stored available_at semantics.",
            "It does not re-fetch or reconstruct missing historical source vintages.",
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
