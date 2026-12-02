"""Append-only operational incident transitions derived from shadow batch results."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path

GENESIS = "GENESIS"
SCHEMA = "runtime-incident-ledger-event/0.1.0"


class RuntimeIncidentError(ValueError):
    """Invalid batch evidence or incident ledger integrity failure."""


def _canonical(value):
    try:
        return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise RuntimeIncidentError("incident payload must contain strict JSON values") from exc


def _hash(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _timestamp(value, label):
    if not isinstance(value, str) or not value.strip():
        raise RuntimeIncidentError(label + " must be a timezone-aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RuntimeIncidentError(label + " is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise RuntimeIncidentError(label + " must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _read(path):
    if not path.exists():
        return []
    rows = []
    previous = GENESIS
    previous_at = None
    try:
        for sequence, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                raise RuntimeIncidentError("blank incident ledger row")
            row = json.loads(line)
            if not isinstance(row, dict) or row.get("schema_version") != SCHEMA:
                raise RuntimeIncidentError("invalid incident ledger schema")
            if row.get("sequence") != sequence or row.get("previous_hash") != previous:
                raise RuntimeIncidentError("incident ledger sequence or chain mismatch")
            supplied = row.get("event_hash")
            unsigned = {key: value for key, value in row.items() if key != "event_hash"}
            if not isinstance(supplied, str) or _hash(unsigned) != supplied:
                raise RuntimeIncidentError("incident ledger event hash mismatch")
            if row.get("event_type") not in {"OPENED", "RESOLVED"}:
                raise RuntimeIncidentError("unsupported incident transition")
            if not all(isinstance(row.get(key), str) and row[key].strip() for key in ("incident_id", "symbol", "reason_code", "batch_hash", "transition_id")):
                raise RuntimeIncidentError("incident ledger identity is incomplete")
            recorded_at = _timestamp(row.get("recorded_at"), "recorded_at")
            if previous_at is not None and recorded_at < previous_at:
                raise RuntimeIncidentError("incident ledger timestamps are out of order")
            rows.append(row)
            previous, previous_at = supplied, recorded_at
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeIncidentError("cannot read incident ledger") from exc
    return rows


def _project(rows):
    active = {}
    seen_transitions = set()
    for row in rows:
        seen_transitions.add(row["transition_id"])
        if row["event_type"] == "OPENED":
            active[row["incident_id"]] = row
        else:
            active.pop(row["incident_id"], None)
    return active, seen_transitions


def _append(path, rows, event):
    row = {"schema_version": SCHEMA, **event, "sequence": len(rows) + 1,
        "previous_hash": rows[-1]["event_hash"] if rows else GENESIS}
    row["event_hash"] = _hash(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(_canonical(row) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    rows.append(row)
    return row


def audit_runtime_incidents(directory):
    path = Path(directory) / "runtime_incidents.jsonl"
    rows = _read(path)
    active, _ = _project(rows)
    return {"schema_version": "runtime-incident-ledger-audit/0.1.0",
        "status": "EMPTY" if not rows else "VALID", "event_count": len(rows),
        "active_count": len(active), "latest_event_hash": rows[-1]["event_hash"] if rows else GENESIS,
        "active_incidents":[{"incident_id":row["incident_id"],"symbol":row["symbol"],"severity":row["severity"],
            "reason_code":row["reason_code"],"error_type":row.get("error_type"),"opened_at":row["recorded_at"]}
            for row in sorted(active.values(),key=lambda item:(item["symbol"],item["incident_id"]))],
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False}


def reconcile_shadow_batch_incidents(directory, batch, *, recorded_at=None):
    """Open incidents for failed symbol cycles and resolve them after a successful retry.

    Only the deterministic per-symbol runner failure status is promoted to an
    incident. Portfolio risk vetoes are expected review outcomes and are not
    operational incidents.
    """
    if not isinstance(batch, dict) or batch.get("schema_version") != "multi-symbol-shadow-batch/0.1.0":
        raise RuntimeIncidentError("unsupported shadow batch schema")
    supplied_hash = batch.get("batch_hash")
    unsigned = {key: value for key, value in batch.items() if key != "batch_hash"}
    if not isinstance(supplied_hash, str) or _hash(unsigned) != supplied_hash:
        raise RuntimeIncidentError("shadow batch hash mismatch")
    symbols = batch.get("symbols")
    results = batch.get("results")
    if (not isinstance(symbols, list) or any(not isinstance(s, str) or not s.strip() for s in symbols)
        or len({s.strip().upper() for s in symbols}) != len(symbols)
        or not isinstance(results, list) or len(symbols) != len(results)):
        raise RuntimeIncidentError("shadow batch symbols/results are inconsistent")
    cutoff = _timestamp(batch.get("as_of"), "batch as_of")
    at = _timestamp(recorded_at, "recorded_at") if recorded_at is not None else datetime.now(timezone.utc)
    if at < cutoff:
        raise RuntimeIncidentError("incident record cannot predate the batch cutoff")
    failures = {}
    completed = set()
    seen_symbols = set()
    for item in results:
        if not isinstance(item, dict) or item.get("symbol") not in symbols or item.get("symbol") in seen_symbols:
            raise RuntimeIncidentError("shadow batch result identity is invalid")
        seen_symbols.add(item["symbol"])
        symbol = item["symbol"].strip().upper() if isinstance(item.get("symbol"), str) else ""
        if not symbol:
            raise RuntimeIncidentError("shadow batch result symbol is invalid")
        if item.get("status") == "FAILED":
            failures[symbol] = item.get("error_type") if isinstance(item.get("error_type"), str) else "UNKNOWN_ERROR"
        elif item.get("status") == "COMPLETED_REVIEW":
            packet = item.get("packet")
            if not isinstance(packet, dict) or item.get("packet_content_hash") != _hash(packet):
                raise RuntimeIncidentError("completed shadow packet hash mismatch")
            completed.add(symbol)
        else:
            raise RuntimeIncidentError("unsupported shadow batch result status")
    if seen_symbols != set(symbols):
        raise RuntimeIncidentError("shadow batch result coverage is incomplete")

    root = Path(directory)
    path = root / "runtime_incidents.jsonl"
    from .pipeline_run_lock import run_lock
    with run_lock(str(root / "runtime_incidents.lock")):
        rows = _read(path)
        active, seen = _project(rows)
        opened, resolved = [], []
        for symbol, error_type in sorted(failures.items()):
            reason = "RUNTIME_CYCLE_FAILED"
            incident_id = _hash({"source": "runtime-shadow-batch", "symbol": symbol, "reason_code": reason})
            transition_id = _hash({"incident_id": incident_id, "event_type": "OPENED", "batch_hash": supplied_hash})
            if incident_id not in active and transition_id not in seen:
                row = _append(path, rows, {"incident_id": incident_id, "event_type": "OPENED",
                    "symbol": symbol, "severity": "HIGH", "reason_code": reason,
                    "error_type": error_type[:120], "batch_hash": supplied_hash,
                    "transition_id": transition_id, "recorded_at": at.isoformat().replace("+00:00", "Z")})
                active[incident_id] = row; seen.add(transition_id); opened.append(incident_id)
        for incident_id, row in sorted(list(active.items())):
            if row.get("symbol") not in completed:
                continue
            transition_id = _hash({"incident_id": incident_id, "event_type": "RESOLVED", "batch_hash": supplied_hash})
            if transition_id in seen:
                continue
            _append(path, rows, {"incident_id": incident_id, "event_type": "RESOLVED",
                "symbol": row["symbol"], "severity": row["severity"], "reason_code": row["reason_code"],
                "batch_hash": supplied_hash, "transition_id": transition_id,
                "recorded_at": at.isoformat().replace("+00:00", "Z")})
            active.pop(incident_id, None); seen.add(transition_id); resolved.append(incident_id)
    return {"schema_version": "runtime-incident-reconciliation/0.1.0",
        "status": "INCIDENTS_OPENED" if opened else ("INCIDENTS_RESOLVED" if resolved else "NO_TRANSITIONS"),
        "opened_incident_ids": opened, "resolved_incident_ids": resolved,
        "active_count": len(active), "ledger_hash": rows[-1]["event_hash"] if rows else GENESIS,
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False}
