"""Integrity-checked cooldown state for optional scheduled macro refresh."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path

SCHEMA = "macro-source-refresh-state/0.1.0"


class MacroSourceRefreshError(ValueError):
    pass


def _utc(value):
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise MacroSourceRefreshError("macro refresh timestamp must be timezone-aware ISO-8601") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise MacroSourceRefreshError("macro refresh timestamp must be timezone-aware ISO-8601")
    return stamp.astimezone(timezone.utc)


def _digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def load_macro_refresh_state(root):
    path = Path(root) / "macro_source_refresh_state.json"
    if not path.exists():
        return None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise MacroSourceRefreshError("macro refresh state is unreadable") from exc
    if not isinstance(state, dict):
        raise MacroSourceRefreshError("macro refresh state must be an object")
    claimed = state.get("state_hash")
    unsigned = {key: value for key, value in state.items() if key != "state_hash"}
    if state.get("schema_version") != SCHEMA or claimed != _digest(unsigned):
        raise MacroSourceRefreshError("macro refresh state integrity failure")
    _utc(state.get("last_attempted_at"))
    if not isinstance(state.get("source_status"), dict):
        raise MacroSourceRefreshError("macro refresh source status must be an object")
    if "status" in state and state.get("status") not in {"COMPLETED", "PARTIAL"}:
        raise MacroSourceRefreshError("macro refresh status is invalid")
    if state.get("profile") is not None and not isinstance(state.get("profile"), dict):
        raise MacroSourceRefreshError("macro refresh profile must be an object")
    return state


def macro_refresh_due(root, *, as_of, interval_seconds, retry_seconds=900, profile=None):
    cutoff = _utc(as_of)
    if (isinstance(interval_seconds, bool) or not isinstance(interval_seconds, (int, float))
            or not math.isfinite(interval_seconds)
            or interval_seconds < 300):
        raise MacroSourceRefreshError("macro refresh interval must be at least 300 seconds")
    if (isinstance(retry_seconds, bool) or not isinstance(retry_seconds, (int, float))
            or not math.isfinite(retry_seconds)
            or retry_seconds < 300):
        raise MacroSourceRefreshError("macro retry interval must be at least 300 seconds")
    if profile is not None and not isinstance(profile, dict):
        raise MacroSourceRefreshError("macro refresh profile must be an object")
    state = load_macro_refresh_state(root)
    if state is None:
        return True, None
    last = _utc(state["last_attempted_at"])
    if last > cutoff:
        raise MacroSourceRefreshError("macro refresh state is after current time")
    if profile is not None and state.get("profile") != profile:
        return True, state
    effective_interval = interval_seconds if state.get("status") == "COMPLETED" else retry_seconds
    return (cutoff - last).total_seconds() >= effective_interval, state


def record_macro_refresh_attempt(root, *, attempted_at, source_status, status="PARTIAL", profile=None):
    stamp = _utc(attempted_at).isoformat().replace("+00:00", "Z")
    if not isinstance(source_status, dict) or not source_status:
        raise MacroSourceRefreshError("macro source status must be a non-empty object")
    if status not in {"COMPLETED", "PARTIAL"}:
        raise MacroSourceRefreshError("macro refresh status must be COMPLETED or PARTIAL")
    if profile is not None and not isinstance(profile, dict):
        raise MacroSourceRefreshError("macro refresh profile must be an object")
    payload = {"schema_version": SCHEMA, "last_attempted_at": stamp,
        "source_status": source_status, "status": status,
        "profile": profile, "execution_authorized": False,
        "order_submission_allowed": False, "live_trading_enabled": False}
    payload["state_hash"] = _digest(payload)
    path = Path(root) / "macro_source_refresh_state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    return payload
