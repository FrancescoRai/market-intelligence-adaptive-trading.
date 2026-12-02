"""Append-only, point-in-time NO-TRADE episode journal with a verifiable hash chain."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Any

SCHEMA = "no-trade-episode/0.1.0"
GENESIS = "GENESIS"


class NoTradeEpisodeError(ValueError):
    """Invalid episode data or ledger integrity failure."""


def _canon(value: Any) -> str:
    try:
        return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise NoTradeEpisodeError("episode must contain strict JSON values") from exc


def _timestamp(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise NoTradeEpisodeError(label + " must be a timezone-aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise NoTradeEpisodeError(label + " is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise NoTradeEpisodeError(label + " must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _stamp(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _hash(value: dict) -> str:
    return hashlib.sha256(_canon(value).encode("utf-8")).hexdigest()


def _validate_episode(episode: dict) -> dict:
    if not isinstance(episode, dict) or episode.get("schema_version") != SCHEMA:
        raise NoTradeEpisodeError("invalid NO-TRADE episode schema")
    required = {"schema_version", "instrument", "session_id", "as_of", "reason", "context_refs",
                "missed_opportunity_review", "reviewed_at", "episode_id"}
    if set(episode) != required:
        raise NoTradeEpisodeError("NO-TRADE episode keys are incomplete or unknown")
    for key in ("instrument", "session_id", "reason"):
        if not isinstance(episode[key], str) or not episode[key].strip():
            raise NoTradeEpisodeError(key + " is required")
    cutoff = _timestamp(episode["as_of"], "episode as_of")
    refs = episode["context_refs"]
    if not isinstance(refs, list) or any(not isinstance(ref, str) or not ref.strip() for ref in refs):
        raise NoTradeEpisodeError("context_refs must be an array of non-empty strings")
    if len(set(refs)) != len(refs):
        raise NoTradeEpisodeError("context_refs must not contain duplicates")
    review = episode["missed_opportunity_review"]
    reviewed_at = episode["reviewed_at"]
    if review is None:
        if reviewed_at is not None:
            raise NoTradeEpisodeError("reviewed_at requires a retrospective review")
    else:
        if not isinstance(review, dict) or not isinstance(reviewed_at, str):
            raise NoTradeEpisodeError("retrospective review and reviewed_at must be supplied together")
        from .counterfactual_methodology_review import validate_review
        validated_review = validate_review(review, as_of=reviewed_at)
        if validated_review["session_id"] != episode["session_id"]:
            raise NoTradeEpisodeError("retrospective review session_id mismatch")
        if _timestamp(reviewed_at, "reviewed_at") < _timestamp(validated_review["evaluation_end"], "evaluation_end"):
            raise NoTradeEpisodeError("retrospective review must follow its closed evaluation window")
    unsigned = {key: value for key, value in episode.items() if key != "episode_id"}
    expected_id = _hash(unsigned)
    if episode["episode_id"] != expected_id:
        raise NoTradeEpisodeError("episode identity hash mismatch")
    _canon(episode)
    return episode


def record_episode(*, instrument, session_id, as_of, reason, context_refs=(), missed_opportunity_review=None,
                   reviewed_at=None):
    if not isinstance(context_refs, (tuple, list)):
        raise NoTradeEpisodeError("context_refs must be a list or tuple")
    episode = {"schema_version": SCHEMA, "instrument": instrument, "session_id": session_id,
        "as_of": _stamp(_timestamp(as_of, "as_of")), "reason": reason,
        "context_refs": list(context_refs), "missed_opportunity_review": missed_opportunity_review,
        "reviewed_at": _stamp(_timestamp(reviewed_at, "reviewed_at")) if reviewed_at is not None else None}
    episode["episode_id"] = _hash(episode)
    return _validate_episode(episode)


def _read_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    previous_hash = GENESIS
    previous_recorded_at = None
    seen = set()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        for sequence, line in enumerate(lines, 1):
            if not line.strip():
                raise NoTradeEpisodeError("blank ledger row at sequence " + str(sequence))
            record = json.loads(line)
            if not isinstance(record, dict):
                raise NoTradeEpisodeError("ledger row must be an object")
            if record.get("ledger_sequence") != sequence or record.get("previous_hash") != previous_hash:
                raise NoTradeEpisodeError("NO-TRADE ledger sequence or chain mismatch")
            supplied = record.get("record_hash")
            unsigned = dict(record); unsigned.pop("record_hash", None)
            if not isinstance(supplied, str) or _hash(unsigned) != supplied:
                raise NoTradeEpisodeError("NO-TRADE ledger record hash mismatch")
            episode = {key: value for key, value in record.items()
                       if key not in {"ledger_sequence", "previous_hash", "recorded_at", "record_hash"}}
            _validate_episode(episode)
            recorded_at = _timestamp(record.get("recorded_at"), "recorded_at")
            episode_at = _timestamp(episode["as_of"], "episode as_of")
            if recorded_at < episode_at:
                raise NoTradeEpisodeError("ledger append predates the episode cutoff")
            if episode["episode_id"] in seen:
                raise NoTradeEpisodeError("duplicate episode identity in ledger")
            if previous_recorded_at is not None and recorded_at < previous_recorded_at:
                raise NoTradeEpisodeError("NO-TRADE ledger timestamps are out of order")
            records.append({**episode, "ledger_sequence": sequence, "previous_hash": previous_hash,
                            "recorded_at": _stamp(recorded_at), "record_hash": supplied})
            seen.add(episode["episode_id"]); previous_hash = supplied; previous_recorded_at = recorded_at
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise NoTradeEpisodeError("cannot read NO-TRADE ledger") from exc
    return records


def append_episode(directory, episode, *, recorded_at=None):
    normalized = _validate_episode(episode)
    appended = _timestamp(recorded_at, "recorded_at") if recorded_at is not None else datetime.now(timezone.utc)
    if appended < _timestamp(normalized["as_of"], "episode as_of"):
        raise NoTradeEpisodeError("ledger append predates the episode cutoff")
    path = Path(directory) / "no_trade_episodes.jsonl"
    records = _read_ledger(path)
    for record in records:
        if record["episode_id"] == normalized["episode_id"]:
            return {"status": "DUPLICATE", "episode_id": normalized["episode_id"],
                    "record_hash": record["record_hash"]}
    if records and appended < _timestamp(records[-1]["recorded_at"], "latest recorded_at"):
        raise NoTradeEpisodeError("append timestamp is older than latest ledger record")
    payload = {**normalized, "ledger_sequence": len(records) + 1,
        "previous_hash": records[-1]["record_hash"] if records else GENESIS, "recorded_at": _stamp(appended)}
    payload["record_hash"] = _hash(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(_canon(payload) + "\n"); handle.flush(); os.fsync(handle.fileno())
    return {"status": "APPENDED", "episode_id": normalized["episode_id"],
            "ledger_sequence": payload["ledger_sequence"], "record_hash": payload["record_hash"]}


def list_episodes(directory, *, as_of=None):
    records = _read_ledger(Path(directory) / "no_trade_episodes.jsonl")
    if as_of is None:
        return records
    cutoff = _timestamp(as_of, "as_of")
    return [record for record in records if _timestamp(record["as_of"], "episode as_of") <= cutoff
            and _timestamp(record["recorded_at"], "recorded_at") <= cutoff]


def audit_episodes(directory):
    records = _read_ledger(Path(directory) / "no_trade_episodes.jsonl")
    return {"schema_version": "no-trade-episode-ledger-audit/0.1.0",
        "status": "EMPTY" if not records else "VALID", "record_count": len(records),
        "latest_record_hash": records[-1]["record_hash"] if records else GENESIS,
        "execution_authorized": False, "live_trading_enabled": False}
