"""Append-only, hash-linked audit ledger for candidate risk review envelopes.

The ledger is review/audit storage only. It does not authorize trading or place orders.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

SCHEMA_VERSION = "risk-review-audit/0.1.0"
GENESIS = "0" * 64


def _canonical(value: Any) -> str:
    def encode(item):
        if isinstance(item, Decimal):
            if not item.is_finite():
                raise ValueError("nonfinite Decimal is not valid audit data")
            return str(item)
        raise TypeError(f"unsupported audit value: {type(item).__name__}")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False, default=encode)


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _timestamp(value: str | None) -> str:
    if value is None:
        value = datetime.now(timezone.utc).isoformat()
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("audit timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc).isoformat()


def _validate_envelope(envelope: dict) -> None:
    if not isinstance(envelope, dict):
        raise ValueError("review envelope must be an object")
    if envelope.get("execution_authorized") is not False:
        raise ValueError("audit store accepts review-only envelopes")
    classification = envelope.get("classification")
    if classification not in {"BLOCKED", "PASS_FOR_RISK_REVIEW"}:
        raise ValueError("unsupported risk review classification")
    if not isinstance(envelope.get("schema_version"), str):
        raise ValueError("schema_version required")


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("risk review ledger unreadable") from exc
    if not isinstance(raw, list):
        raise ValueError("risk review ledger must be a list")
    previous = GENESIS
    ids: set[str] = set()
    for index, record in enumerate(raw):
        if not isinstance(record, dict):
            raise ValueError("ledger record malformed")
        sequence = record.get("sequence")
        if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence != index:
            raise ValueError("ledger sequence mismatch")
        try:
            recorded_at = record.get("recorded_at")
            parsed_at = datetime.fromisoformat(recorded_at.replace("Z", "+00:00"))
            if parsed_at.tzinfo is None or parsed_at.utcoffset() is None:
                raise ValueError("recorded_at must be timezone-aware")
        except (AttributeError, TypeError, ValueError) as exc:
            raise ValueError("ledger recorded_at timestamp invalid") from exc
        if record.get("previous_hash") != previous:
            raise ValueError("ledger chain mismatch")
        record_hash = record.get("record_hash")
        payload = {k: v for k, v in record.items() if k != "record_hash"}
        if not isinstance(record_hash, str) or _hash(_canonical(payload)) != record_hash:
            raise ValueError("ledger record hash mismatch")
        if record.get("review_id") in ids:
            raise ValueError("duplicate review id in ledger")
        ids.add(record.get("review_id"))
        previous = record_hash
    return raw


def append_risk_review(path: str | Path, envelope: dict, *, recorded_at: str | None = None) -> dict:
    """Append a validated, idempotent review envelope to a hash-linked JSON ledger."""
    _validate_envelope(envelope)
    target = Path(path)
    records = _read(target)
    review_id = envelope.get("review_id")
    if not isinstance(review_id, str) or not review_id.strip():
        review_id = _hash(_canonical(envelope))
    for record in records:
        if record.get("review_id") == review_id:
            if record.get("envelope_hash") != _hash(_canonical(envelope)):
                raise ValueError("review id collision: payload differs")
            return {"status": "ALREADY_RECORDED", "review_id": review_id, "record_hash": record["record_hash"]}
    payload = {
        "schema_version": SCHEMA_VERSION,
        "sequence": len(records),
        "review_id": review_id,
        "recorded_at": _timestamp(recorded_at),
        "previous_hash": records[-1]["record_hash"] if records else GENESIS,
        "envelope_hash": _hash(_canonical(envelope)),
        "envelope": envelope,
    }
    payload["record_hash"] = _hash(_canonical(payload))
    records.append(payload)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".tmp")
    temp.write_text(_canonical(records) + "\n", encoding="utf-8")
    temp.replace(target)
    return {"status": "RECORDED", "review_id": review_id, "record_hash": payload["record_hash"], "sequence": payload["sequence"]}


def read_risk_review_ledger(path: str | Path) -> list[dict]:
    """Return verified records; integrity errors raise and never silently reset."""
    return _read(Path(path))
