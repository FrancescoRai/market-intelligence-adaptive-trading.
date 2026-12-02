"""Cutoff-aware administrative order-intent book for local MIATS operations.

Reads immutable intent JSON files, validates their full lifecycle and compiles
an operator queue. It never creates broker orders or simulates fills.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from .offline_order_intent_integrity import validate_intent_snapshot

SCHEMA = "offline-order-intent-book/0.1.0"
TERMINAL = {"PAPER_CLOSED", "REJECTED", "CANCELLED", "EXPIRED"}
REVIEW_QUEUE = {"DRAFT", "REVIEWED", "PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL"}

def _time(value):
    if not isinstance(value, str):
        raise ValueError("timezone-aware timestamp required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def _hash(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def compile_order_intent_book(directory, *, as_of, instrument=None):
    """Compile all JSON intents visible at as_of; malformed files fail closed."""
    cutoff = _time(as_of)
    root = Path(directory)
    target_instrument = str(instrument).strip().upper() if instrument else None
    base = {
        "schema_version": SCHEMA, "as_of": cutoff.isoformat(),
        "instrument_filter": target_instrument, "read_only": True,
        "execution_authorized": False, "broker_submission_allowed": False,
        "live_trading_enabled": False,
    }
    if not root.exists():
        result = {**base, "status": "EMPTY", "intents": [], "queue": [],
                  "counts": {"total": 0, "visible": 0, "future": 0, "invalid": 0},
                  "issues": [], "next_actions": []}
        result["book_hash"] = _hash(result)
        return result
    if not root.is_dir():
        raise ValueError("order-intent path must be a directory")

    rows, issues, future = [], [], 0
    seen = set()
    for path in sorted(root.glob("*.json"), key=lambda p: p.name):
        try:
            raw = path.read_text(encoding="utf-8")
            intent = json.loads(raw, parse_constant=lambda x: (_ for _ in ()).throw(ValueError("non-finite JSON")),
                                object_pairs_hook=_unique_object)
            if not isinstance(intent, dict):
                raise ValueError("intent root must be object")
            intent_id = intent.get("intent_id")
            if not isinstance(intent_id, str) or not intent_id.strip():
                raise ValueError("intent_id missing")
            if intent_id in seen:
                issues.append({"file": path.name, "code": "DUPLICATE_INTENT_ID", "intent_id": intent_id})
                continue
            seen.add(intent_id)
            created = _time(intent.get("created_at"))
            if created > cutoff:
                future += 1
                continue
            if target_instrument and str(intent.get("instrument", "")).upper() != target_instrument:
                continue
            integrity = validate_intent_snapshot(intent, as_of=cutoff.isoformat())
            expiry = intent.get("expiry")
            expired = False
            if expiry:
                try:
                    expired = _time(expiry) <= cutoff and intent.get("status") in {"DRAFT", "REVIEWED", "PAPER_QUEUED"}
                except ValueError:
                    integrity["valid"] = False
                    integrity["errors"] = list(integrity.get("errors", [])) + ["EXPIRY_TIMESTAMP_INVALID"]
            row = {
                "intent_id": intent_id, "instrument": str(intent.get("instrument", "")).upper(),
                "side": intent.get("side"), "status": intent.get("status"),
                "version": intent.get("version"), "created_at": intent.get("created_at"),
                "decision_id": intent.get("decision_id"), "scenario_id": intent.get("scenario_id"),
                "quantity": intent.get("quantity"), "order_type": intent.get("order_type"),
                "expiry": expiry, "expired_pending_review": expired,
                "integrity_valid": bool(integrity.get("valid")),
                "integrity_errors": integrity.get("errors", []),
                "integrity_hash": integrity.get("integrity_hash"),
            }
            if not integrity.get("valid"):
                issues.append({"file": path.name, "code": "INTENT_INTEGRITY_FAILED",
                               "intent_id": intent_id, "errors": integrity.get("errors", [])})
            rows.append(row)
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
            issues.append({"file": path.name, "code": "INTENT_FILE_INVALID",
                           "detail": type(exc).__name__ + ": " + str(exc)})

    rows.sort(key=lambda x: (x.get("created_at") or "", x["intent_id"]))
    queue = [r for r in rows if r["status"] in REVIEW_QUEUE]
    invalid = sum(not r["integrity_valid"] for r in rows)
    counts = {
        "total": len(list(root.glob("*.json"))), "visible": len(rows),
        "future": future, "invalid": invalid,
        "draft": sum(r["status"] == "DRAFT" for r in rows),
        "reviewed": sum(r["status"] == "REVIEWED" for r in rows),
        "paper_queued": sum(r["status"] == "PAPER_QUEUED" for r in rows),
        "paper_open": sum(r["status"] == "PAPER_OPEN" for r in rows),
        "paper_partial": sum(r["status"] == "PAPER_PARTIAL" for r in rows),
        "terminal": sum(r["status"] in TERMINAL for r in rows),
        "expired_pending_review": sum(r["expired_pending_review"] for r in rows),
    }
    actions = []
    if invalid or issues:
        actions.append({"priority": "P0", "action": "QUARANTINE_AND_REVIEW_INVALID_INTENTS"})
    if counts["draft"]:
        actions.append({"priority": "P1", "action": "REVIEW_DRAFT_INTENTS", "count": counts["draft"]})
    if counts["expired_pending_review"]:
        actions.append({"priority": "P1", "action": "CANCEL_OR_REASSESS_EXPIRED_INTENTS",
                        "count": counts["expired_pending_review"]})
    if counts["paper_open"] or counts["paper_partial"]:
        actions.append({"priority": "P1", "action": "RECONCILE_OPEN_PAPER_INTENTS",
                        "count": counts["paper_open"] + counts["paper_partial"]})
    status = "BLOCKED" if invalid or issues else "BOOK_READY" if rows else "EMPTY"
    result = {**base, "status": status, "intents": rows, "queue": queue,
              "counts": counts, "issues": issues, "next_actions": actions,
              "limitations": ["Administrative intent ledger only; not broker orders.",
                              "PAPER lifecycle states are operator-recorded labels, not verified fills.",
                              "Future-created intents are excluded from this as-of view."]}
    result["book_hash"] = _hash(result)
    return result

def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + str(key))
        result[key] = value
    return result
