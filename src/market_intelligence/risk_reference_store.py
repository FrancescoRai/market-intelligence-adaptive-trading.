"""Append-only persistent risk reference snapshots (daily baseline and equity high-water).

UTC date is deliberately used as a deterministic day key; this does not claim to match
broker sessions. Callers must supply fresh, VALID account snapshots. This module is
review-only and never authorizes execution.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
from typing import Any

from .risk_snapshots import SnapshotEnvelope, AccountSnapshot


SCHEMA = "risk-reference-ledger/1.0"


class RiskReferenceStoreError(ValueError):
    """Raised on malformed, corrupt, or conflicting reference ledger state."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise RiskReferenceStoreError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _account_key(snapshot: Any) -> tuple[str, str, str]:
    env = getattr(snapshot, "envelope", None)
    if env is None or not all(isinstance(v, str) and v.strip() for v in
                              (env.account_scope, env.broker, env.server)):
        raise RiskReferenceStoreError("account scope, broker and server are required")
    return env.account_scope, env.broker, env.server


def _validate_snapshot(snapshot: Any) -> Decimal:
    env = getattr(snapshot, "envelope", None)
    equity = getattr(snapshot, "equity", None)
    if env is None or env.quality_status != "VALID" or env.freshness_status != "FRESH":
        raise RiskReferenceStoreError("snapshot must be VALID and FRESH")
    if not isinstance(equity, Decimal) or not equity.is_finite() or equity <= 0:
        raise RiskReferenceStoreError("equity must be a finite positive Decimal")
    _parse_utc(env.observed_at)
    return equity


def _snapshot_payload(snapshot: AccountSnapshot) -> dict:
    env = snapshot.envelope
    return {
        "envelope": asdict(env),
        "account_currency": snapshot.account_currency,
        "balance": str(snapshot.balance) if snapshot.balance is not None else None,
        "equity": str(snapshot.equity),
        "margin_used": str(snapshot.margin_used) if snapshot.margin_used is not None else None,
        "margin_free": str(snapshot.margin_free) if snapshot.margin_free is not None else None,
        "margin_level_percent": str(snapshot.margin_level_percent) if snapshot.margin_level_percent is not None else None,
        "leverage": snapshot.leverage,
    }


def _restore(payload: dict) -> AccountSnapshot:
    env_data = payload["envelope"]
    env_data["missing_fields"] = tuple(env_data.get("missing_fields", ()))
    env_data["warnings"] = tuple(env_data.get("warnings", ()))
    env = SnapshotEnvelope(**env_data)
    return AccountSnapshot(
        envelope=env, account_currency=payload.get("account_currency"),
        balance=Decimal(payload["balance"]) if payload.get("balance") is not None else None,
        equity=Decimal(payload["equity"]),
        margin_used=Decimal(payload["margin_used"]) if payload.get("margin_used") is not None else None,
        margin_free=Decimal(payload["margin_free"]) if payload.get("margin_free") is not None else None,
        margin_level_percent=Decimal(payload["margin_level_percent"]) if payload.get("margin_level_percent") is not None else None,
        leverage=payload.get("leverage"),
    )


def _hash(record: dict) -> str:
    raw = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class RiskReferenceStore:
    """Validated append-only ledger for daily baselines and high-water snapshots."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def _read(self) -> list[dict]:
        if not self.path.exists():
            return []
        records = []
        previous = "GENESIS"
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                for line_number, line in enumerate(handle, 1):
                    if not line.strip():
                        raise RiskReferenceStoreError(f"blank record at line {line_number}")
                    record = json.loads(line)
                    if not isinstance(record, dict) or record.get("sequence") != line_number:
                        raise RiskReferenceStoreError(f"invalid sequence at line {line_number}")
                    if record.get("previous_hash") != previous:
                        raise RiskReferenceStoreError(f"chain break at line {line_number}")
                    supplied = record.get("record_hash")
                    unsigned = dict(record); unsigned.pop("record_hash", None)
                    if not isinstance(supplied, str) or _hash(unsigned) != supplied:
                        raise RiskReferenceStoreError(f"hash mismatch at line {line_number}")
                    if record.get("kind") not in {"DAILY_BASELINE", "HIGH_WATER"}:
                        raise RiskReferenceStoreError(f"unknown kind at line {line_number}")
                    _parse_utc(record["recorded_at"])
                    _restore(record["snapshot"])
                    records.append(record); previous = supplied
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, RiskReferenceStoreError):
                raise
            raise RiskReferenceStoreError(f"ledger invalid: {exc}") from exc
        return records

    def _append(self, kind: str, snapshot: AccountSnapshot, *, recorded_at: str | None = None) -> dict:
        equity = _validate_snapshot(snapshot)
        _account_key(snapshot)
        timestamp = recorded_at or _utc_now()
        _parse_utc(timestamp)
        records = self._read()
        if records and _parse_utc(timestamp) < _parse_utc(records[-1]["recorded_at"]):
            raise RiskReferenceStoreError("append timestamp is older than the latest ledger record")
        record = {
            "schema": SCHEMA, "sequence": len(records) + 1,
            "previous_hash": records[-1]["record_hash"] if records else "GENESIS",
            "kind": kind, "recorded_at": timestamp,
            "account_key": list(_account_key(snapshot)),
            "snapshot": _snapshot_payload(snapshot), "equity": str(equity),
        }
        record["record_hash"] = _hash(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
            handle.flush(); os.fsync(handle.fileno())
        return record

    def capture_daily_baseline(self, snapshot: AccountSnapshot, *, recorded_at: str | None = None) -> AccountSnapshot:
        """Capture once per account key and UTC date; duplicate capture is refused."""
        day = _parse_utc(snapshot.envelope.observed_at).date().isoformat()
        key = _account_key(snapshot)
        for record in self._read():
            if record["kind"] == "DAILY_BASELINE" and tuple(record["account_key"]) == key:
                if _parse_utc(record["snapshot"]["envelope"]["observed_at"]).date().isoformat() == day:
                    raise RiskReferenceStoreError("daily baseline already exists for this account and UTC date")
        self._append("DAILY_BASELINE", snapshot, recorded_at=recorded_at)
        return snapshot

    def get_daily_baseline(self, snapshot: AccountSnapshot, *, as_of: str | None = None) -> AccountSnapshot | None:
        day = _parse_utc(snapshot.envelope.observed_at).date().isoformat()
        key = _account_key(snapshot)
        cutoff = _parse_utc(as_of) if as_of is not None else None
        matches = [r for r in self._read() if r["kind"] == "DAILY_BASELINE"
                   and tuple(r["account_key"]) == key
                   and (cutoff is None or _parse_utc(r["recorded_at"]) <= cutoff)
                   and _parse_utc(r["snapshot"]["envelope"]["observed_at"]).date().isoformat() == day]
        if len(matches) > 1:
            raise RiskReferenceStoreError("duplicate daily baseline records detected")
        return _restore(matches[0]["snapshot"]) if matches else None

    def update_high_water(self, snapshot: AccountSnapshot, *, recorded_at: str | None = None, as_of: str | None = None) -> AccountSnapshot:
        """Append snapshot only if it raises (or initializes) the account HWM."""
        equity = _validate_snapshot(snapshot); key = _account_key(snapshot)
        records = self._read()
        cutoff = _parse_utc(as_of) if as_of is not None else None
        if cutoff is not None and _parse_utc(snapshot.envelope.received_at) > cutoff:
            raise RiskReferenceStoreError("high-water input was received after decision cutoff")
        if cutoff is not None:
            records = [r for r in records if _parse_utc(r["recorded_at"]) <= cutoff]
        previous = [r for r in records if r["kind"] == "HIGH_WATER" and tuple(r["account_key"]) == key]
        if previous:
            last = previous[-1]
            last_snapshot = _restore(last["snapshot"])
            if _parse_utc(snapshot.envelope.observed_at) < _parse_utc(last_snapshot.envelope.observed_at):
                raise RiskReferenceStoreError("high-water update snapshot is chronologically older")
            if equity <= last_snapshot.equity:
                return last_snapshot
        self._append("HIGH_WATER", snapshot, recorded_at=recorded_at)
        return snapshot

    def get_high_water(self, snapshot: AccountSnapshot, *, as_of: str | None = None) -> AccountSnapshot | None:
        key = _account_key(snapshot)
        cutoff = _parse_utc(as_of) if as_of is not None else None
        records = [r for r in self._read() if r["kind"] == "HIGH_WATER" and tuple(r["account_key"]) == key
                   and (cutoff is None or _parse_utc(r["recorded_at"]) <= cutoff)]
        if not records:
            return None
        return _restore(records[-1]["snapshot"])
