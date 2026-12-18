"""Restartable local scheduler for review-only runtime shadow batches."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time

from .pipeline_run_lock import run_lock

GENESIS = "GENESIS"
SCHEMA = "runtime-shadow-scheduler-event/0.1.0"


class RuntimeShadowSchedulerError(ValueError):
    """Invalid scheduler configuration or journal integrity failure."""


def _canonical(value):
    try:
        return json.dumps(value, sort_keys=True, ensure_ascii=False,
            separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise RuntimeShadowSchedulerError("scheduler event must be strict JSON") from exc


def _hash(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _read_events(path):
    if not path.exists():
        return []
    events, previous = [], GENESIS
    try:
        for sequence, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            event = json.loads(line)
            supplied = event.get("event_hash") if isinstance(event, dict) else None
            unsigned = {key: value for key, value in event.items() if key != "event_hash"} if isinstance(event, dict) else {}
            if (not isinstance(event, dict) or event.get("schema_version") != SCHEMA
                or event.get("sequence") != sequence or event.get("previous_hash") != previous
                or event.get("event_type") not in {"STARTED", "COMPLETED", "FAILED"}
                or not isinstance(supplied, str) or _hash(unsigned) != supplied):
                raise RuntimeShadowSchedulerError("scheduler journal integrity failure")
            if not isinstance(event.get("cycle_id"), str) or not event["cycle_id"]:
                raise RuntimeShadowSchedulerError("scheduler cycle identity is missing")
            events.append(event); previous = supplied
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeShadowSchedulerError("cannot read scheduler journal") from exc
    return events


def _append(path, events, event):
    row = {"schema_version": SCHEMA, **event, "sequence": len(events) + 1,
        "previous_hash": events[-1]["event_hash"] if events else GENESIS}
    row["event_hash"] = _hash(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(_canonical(row) + "\n"); handle.flush(); os.fsync(handle.fileno())
    events.append(row)
    return row


def _utc(value):
    if not isinstance(value, str):
        raise RuntimeShadowSchedulerError("cycle cutoff must be timezone-aware")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RuntimeShadowSchedulerError("cycle cutoff is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise RuntimeShadowSchedulerError("cycle cutoff must be timezone-aware")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def run_periodic_shadow_scheduler(*, run_cycle, state_dir, interval_seconds,
        max_cycles=None, prepare_cycle=None, stop_requested=lambda: False, sleep_fn=time.sleep,
        clock_fn=lambda: datetime.now(timezone.utc)):
    """Run and journal review-only cycles; resume an interrupted cycle on restart.

    ``run_cycle`` receives ``(cycle_id, cutoff, resume)`` and returns a strict
    JSON mapping with ``status`` plus optional ``batch_hash``. A process crash
    after STARTED leaves the same cycle/cutoff pending for checkpoint resume.
    """
    if not callable(run_cycle):
        raise RuntimeShadowSchedulerError("run_cycle must be callable")
    if prepare_cycle is not None and not callable(prepare_cycle):
        raise RuntimeShadowSchedulerError("prepare_cycle must be callable when supplied")
    if isinstance(interval_seconds, bool) or not isinstance(interval_seconds, (int, float)) or interval_seconds < 5:
        raise RuntimeShadowSchedulerError("interval_seconds must be at least 5")
    if max_cycles is not None and (isinstance(max_cycles, bool) or not isinstance(max_cycles, int) or max_cycles < 1):
        raise RuntimeShadowSchedulerError("max_cycles must be a positive integer")
    root = Path(state_dir).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    journal, alerts = root / "scheduler_events.jsonl", root / "scheduler_alerts.jsonl"
    events, completed, failed = [], 0, 0
    with run_lock(str(root / "scheduler.lock")):
        events = _read_events(journal)
        last_start = next((event for event in reversed(events) if event["event_type"] == "STARTED"), None)
        last_terminal_for_start = None
        if last_start:
            last_terminal_for_start = next((event for event in reversed(events)
                if event["cycle_id"] == last_start["cycle_id"] and event["event_type"] in {"COMPLETED", "FAILED"}), None)
        pending = last_start if last_start and last_terminal_for_start is None else None
        cycle_count = 0
        while (max_cycles is None or cycle_count < max_cycles) and not stop_requested():
            if pending:
                cycle_id, cutoff, resume = pending["cycle_id"], pending["cutoff"], True
                cycle_context = pending.get("cycle_context")
                if prepare_cycle is not None:
                    cycle_context = prepare_cycle(cycle_id, True, cycle_context)
                    _canonical(cycle_context)
                pending = None
            else:
                cycle_id = f"cycle-{len(events) + 1:08d}"
                cycle_context = prepare_cycle(cycle_id, False, None) if prepare_cycle is not None else None
                if cycle_context is not None:
                    _canonical(cycle_context)
                cutoff = _utc(clock_fn().isoformat())
                resume = False
                start_event={"event_type": "STARTED", "cycle_id": cycle_id,
                    "cutoff": cutoff, "recorded_at": _utc(clock_fn().isoformat())}
                if cycle_context is not None:
                    start_event["cycle_context"] = cycle_context
                _append(journal, events, start_event)
            started = time.monotonic()
            try:
                result = run_cycle(cycle_id, cutoff, resume)
                if not isinstance(result, dict):
                    raise RuntimeShadowSchedulerError("run_cycle must return an object")
                _canonical(result)
                status = result.get("status")
                if status not in {"COMPLETED", "COMPLETED_WITH_FAILURES"}:
                    raise RuntimeShadowSchedulerError("run_cycle returned an unsupported status")
                is_failure = status == "COMPLETED_WITH_FAILURES"
                event_type = "FAILED" if is_failure else "COMPLETED"
                _append(journal, events, {"event_type": event_type, "cycle_id": cycle_id,
                    "cutoff": cutoff, "recorded_at": _utc(clock_fn().isoformat()),
                    "batch_hash": result.get("batch_hash"), "status": status,
                    **({"reason_code": result["reason_code"]} if isinstance(result.get("reason_code"),str) else {}),
                    **({"source_sync": result["source_sync"]} if isinstance(result.get("source_sync"),dict) else {})})
                if is_failure:
                    alert = {"schema_version": "runtime-shadow-scheduler-alert/0.1.0",
                        "cycle_id": cycle_id, "cutoff": cutoff, "severity": "HIGH",
                        "reason_code": result.get("reason_code", "SHADOW_BATCH_FAILED"),
                        "batch_hash": result.get("batch_hash"),
                        **({"source_sync": result["source_sync"]} if isinstance(result.get("source_sync"),dict) else {})}
                    with alerts.open("a", encoding="utf-8", newline="\n") as handle:
                        handle.write(_canonical(alert) + "\n"); handle.flush(); os.fsync(handle.fileno())
                    failed += 1
                else:
                    completed += 1
            except Exception as exc:
                _append(journal, events, {"event_type": "FAILED", "cycle_id": cycle_id,
                    "cutoff": cutoff, "recorded_at": _utc(clock_fn().isoformat()),
                    "status": "FAILED", "error_type": type(exc).__name__})
                alert = {"schema_version": "runtime-shadow-scheduler-alert/0.1.0",
                    "cycle_id": cycle_id, "cutoff": cutoff, "severity": "HIGH",
                    "reason_code": "SCHEDULER_CYCLE_EXCEPTION", "error_type": type(exc).__name__}
                with alerts.open("a", encoding="utf-8", newline="\n") as handle:
                    handle.write(_canonical(alert) + "\n"); handle.flush(); os.fsync(handle.fileno())
                failed += 1
            cycle_count += 1
            if max_cycles is None or cycle_count < max_cycles:
                sleep_fn(max(0.0, float(interval_seconds) - (time.monotonic() - started)))
    final_status = "STOPPED" if stop_requested() else "COMPLETED_WITH_FAILURES" if failed else "COMPLETED"
    return {"schema_version": "runtime-shadow-scheduler-summary/0.1.0",
        "status": final_status, "cycles_run": cycle_count,
        "cycles_completed": completed, "cycles_failed": failed,
        "journal_path": str(journal), "alert_path": str(alerts),
        "execution_authorized": False, "order_submission_allowed": False,
        "live_trading_enabled": False}


def audit_shadow_scheduler(state_dir):
    root = Path(state_dir).expanduser()
    events = _read_events(root / "scheduler_events.jsonl")
    active = {}
    for event in events:
        if event["event_type"] == "STARTED":
            active[event["cycle_id"]] = event
        else:
            active.pop(event["cycle_id"], None)
    return {"status": "EMPTY" if not events else "VALID", "event_count": len(events),
        "pending_cycle_ids": sorted(active), "latest_event_hash": events[-1]["event_hash"] if events else GENESIS,
        "execution_authorized": False, "order_submission_allowed": False,
        "live_trading_enabled": False}
