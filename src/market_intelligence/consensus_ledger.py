"""Append-only point-in-time ledger for macro consensus observations.

This module records sourced expectations as observations, not as trade signals.
It never substitutes model estimates for survey/provider consensus and never
backdates system availability.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib
import json
import os
import re
from typing import Any


CONSENSUS_SCHEMA_VERSION = "macro-consensus-observation/0.1.0"
_FORECAST_TYPES = {"SURVEY_CONSENSUS", "PROVIDER_CONSENSUS", "MODEL_ESTIMATE"}
_LINK_STATES = {
    "VERIFIED_LOCAL_SCHEDULE_VERSION",
    "EXTERNAL_REFERENCE_UNVERIFIED",
    "UNLINKED",
}
_HISTORICAL_BASES = {
    "CURRENT_SYSTEM_CAPTURE",
    "HISTORICAL_AVAILABILITY_UNVERIFIED",
}
_HASH_BASES = {"RAW_PROVIDER_RESPONSE", "NORMALIZED_INPUT_FIELDS"}
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,191}$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")


class ConsensusLedgerError(ValueError):
    """Invalid, inconsistent, or conflicting consensus observation."""


class ConsensusLedgerConflict(ConsensusLedgerError):
    """An immutable consensus observation ID already exists with other content."""


def _timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConsensusLedgerError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ConsensusLedgerError(f"{field} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ConsensusLedgerError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ConsensusLedgerError(f"{field} must be a safe non-empty identifier")
    return value


def _nonempty(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConsensusLedgerError(f"{field} must be a non-empty string")
    return value.strip()


def _decimal_string(value: Any, field: str) -> str:
    if not isinstance(value, (str, Decimal)):
        raise ConsensusLedgerError(f"{field} must be supplied as a decimal string")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ConsensusLedgerError(f"{field} must be a finite decimal value") from exc
    if not number.is_finite():
        raise ConsensusLedgerError(f"{field} must be a finite decimal value")
    return format(number, "f")


def _canonical(value: dict) -> bytes:
    try:
        return (
            json.dumps(
                value, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            ) + "\n"
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ConsensusLedgerError(f"Record is not canonical JSON: {exc}") from exc


def validate_consensus_observation(record: dict) -> dict:
    """Validate and normalize one immutable consensus/estimate snapshot."""
    if not isinstance(record, dict):
        raise ConsensusLedgerError("Consensus observation must be an object")
    result = dict(record)
    if result.get("schema_version", CONSENSUS_SCHEMA_VERSION) != CONSENSUS_SCHEMA_VERSION:
        raise ConsensusLedgerError("Unsupported consensus observation schema_version")
    result["schema_version"] = CONSENSUS_SCHEMA_VERSION

    for field in (
        "event_id", "event_version_id", "metric_id", "measure_definition",
        "unit", "reference_period", "seasonal_adjustment", "rate_basis",
        "release_stage", "provider_id", "source_family_id", "source_edition_id",
        "aggregation_method", "source_reference",
    ):
        result[field] = _nonempty(result.get(field), field)
    result["event_id"] = _id(result["event_id"], "event_id")
    result["event_version_id"] = _id(result["event_version_id"], "event_version_id")
    result["metric_id"] = _id(result["metric_id"], "metric_id")
    result["provider_id"] = _id(result["provider_id"], "provider_id")
    result["source_family_id"] = _id(result["source_family_id"], "source_family_id")
    result["source_edition_id"] = _id(result["source_edition_id"], "source_edition_id")

    forecast_type = result.get("forecast_type")
    if not isinstance(forecast_type, str) or forecast_type not in _FORECAST_TYPES:
        raise ConsensusLedgerError(
            "forecast_type must be SURVEY_CONSENSUS, PROVIDER_CONSENSUS or MODEL_ESTIMATE"
        )
    result["forecast_type"] = forecast_type
    result["value"] = _decimal_string(result.get("value"), "value")

    for field in ("first_seen_at", "available_at"):
        result[field] = _timestamp(result.get(field), field)
    if result["available_at"] != result["first_seen_at"]:
        raise ConsensusLedgerError(
            "available_at must equal first_seen_at for system-captured consensus snapshots"
        )
    if result.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
        raise ConsensusLedgerError("availability_basis must be FIRST_OBSERVED_BY_SYSTEM")

    provider_updated_at = result.get("provider_updated_at")
    if provider_updated_at is not None:
        provider_updated_at = _timestamp(provider_updated_at, "provider_updated_at")
        if provider_updated_at > result["first_seen_at"]:
            raise ConsensusLedgerError("provider_updated_at cannot be later than first_seen_at")
        result["provider_updated_at"] = provider_updated_at

    link_status = result.get("event_version_link_status")
    if not isinstance(link_status, str) or link_status not in _LINK_STATES:
        raise ConsensusLedgerError("event_version_link_status is unsupported")
    result["event_version_link_status"] = link_status
    source_id = result.get("event_version_source_id")
    if source_id is not None:
        result["event_version_source_id"] = _id(source_id, "event_version_source_id")
    if link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION" and not source_id:
        raise ConsensusLedgerError("verified event-version linkage requires event_version_source_id")

    scheduled_at = result.get("scheduled_at")
    if scheduled_at is not None:
        scheduled_at = _timestamp(scheduled_at, "scheduled_at")
        result["scheduled_at"] = scheduled_at

    historical_basis = result.get(
        "historical_availability_basis", "CURRENT_SYSTEM_CAPTURE"
    )
    if not isinstance(historical_basis, str) or historical_basis not in _HISTORICAL_BASES:
        raise ConsensusLedgerError("historical_availability_basis is unsupported")
    result["historical_availability_basis"] = historical_basis

    if historical_basis == "HISTORICAL_AVAILABILITY_UNVERIFIED":
        point_in_time_status = "HISTORICAL_AVAILABILITY_UNVERIFIED"
    elif scheduled_at is None:
        point_in_time_status = "SCHEDULE_UNKNOWN"
    elif result["available_at"] >= scheduled_at:
        point_in_time_status = "AFTER_SCHEDULED_RELEASE"
    elif link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION":
        point_in_time_status = "PRE_RELEASE_VERIFIED"
    else:
        point_in_time_status = "PRE_RELEASE_TIME_ONLY"
    point_in_time_eligible = point_in_time_status == "PRE_RELEASE_VERIFIED"
    if "point_in_time_status" in result and result["point_in_time_status"] != point_in_time_status:
        raise ConsensusLedgerError("point_in_time_status conflicts with timestamps and provenance")
    if "point_in_time_eligible" in result and result["point_in_time_eligible"] is not point_in_time_eligible:
        raise ConsensusLedgerError("point_in_time_eligible conflicts with timestamps and provenance")
    result["point_in_time_status"] = point_in_time_status
    result["point_in_time_eligible"] = point_in_time_eligible

    if "source_family_count" in result and result["source_family_count"] is not None:
        count = result["source_family_count"]
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ConsensusLedgerError("source_family_count must be a positive integer when supplied")

    payload_hash = result.get("source_payload_sha256")
    if not isinstance(payload_hash, str) or not _SHA256.fullmatch(payload_hash):
        raise ConsensusLedgerError("source_payload_sha256 must be a lowercase SHA-256 digest")
    hash_basis = result.get("source_payload_hash_basis")
    if not isinstance(hash_basis, str) or hash_basis not in _HASH_BASES:
        raise ConsensusLedgerError("source_payload_hash_basis is unsupported")
    result["source_payload_hash_basis"] = hash_basis

    if "raw_source_locator" in result and result["raw_source_locator"] is not None:
        result["raw_source_locator"] = _nonempty(
            result["raw_source_locator"], "raw_source_locator"
        )
    if "limitations" in result and (
        not isinstance(result["limitations"], list)
        or not all(isinstance(item, str) for item in result["limitations"])
    ):
        raise ConsensusLedgerError("limitations must be a list of strings")
    if "cutoff_verified" in result:
        raise ConsensusLedgerError("cutoff_verified is derived at query time and cannot be persisted")

    supplied_id = result.pop("consensus_observation_id", None)
    digest = hashlib.sha256(_canonical(result)).hexdigest()
    generated_id = f"cons_{digest[:32]}"
    if supplied_id is not None and supplied_id != generated_id:
        raise ConsensusLedgerError("consensus_observation_id does not match normalized record content")
    result["consensus_observation_id"] = generated_id
    return result


def _read_envelope(path: Path) -> dict:
    try:
        envelope = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConsensusLedgerError(f"Cannot read consensus record {path}: {exc}") from exc
    if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
        raise ConsensusLedgerError(f"Malformed consensus ledger envelope: {path}")
    expected = hashlib.sha256(_canonical(envelope["payload"])).hexdigest()
    if envelope.get("payload_sha256") != expected:
        raise ConsensusLedgerError(f"Consensus ledger payload hash mismatch: {path}")
    return envelope["payload"]


def record_consensus_observation(root: str | Path, record: dict) -> Path:
    """Persist an immutable snapshot; identical retries are idempotent."""
    validated = validate_consensus_observation(record)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink():
        raise ConsensusLedgerError("Consensus ledger root cannot be a symlink")
    destination = root / f"{validated['consensus_observation_id']}.json"
    envelope = {
        "payload": validated,
        "payload_sha256": hashlib.sha256(_canonical(validated)).hexdigest(),
    }
    try:
        with destination.open("xb") as stream:
            stream.write(_canonical(envelope))
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        existing = _read_envelope(destination)
        if _canonical(existing) == _canonical(validated):
            return destination
        raise ConsensusLedgerConflict(
            f"Immutable consensus observation already exists with different content: {destination}"
        )
    except OSError as exc:
        raise ConsensusLedgerError(f"Cannot persist consensus observation {destination}: {exc}") from exc
    return destination


def load_consensus_observations(
    root: str | Path,
    *,
    as_of: str | datetime | None = None,
) -> list[dict]:
    """Load immutable snapshots available by cutoff and derive cutoff_verified."""
    root = Path(root)
    if root.is_symlink():
        raise ConsensusLedgerError("Consensus ledger root cannot be a symlink")
    if not root.exists():
        return []
    if not root.is_dir():
        raise ConsensusLedgerError("Consensus ledger root must be a directory")
    if isinstance(as_of, datetime):
        cutoff = _timestamp(as_of.isoformat(), "as_of")
    elif as_of is not None:
        cutoff = _timestamp(as_of, "as_of")
    else:
        cutoff = None

    records = []
    for path in sorted(root.glob("*.json")):
        if path.is_symlink() or not path.is_file():
            raise ConsensusLedgerError(f"Unsafe consensus ledger entry: {path}")
        payload = _read_envelope(path)
        validated = validate_consensus_observation(payload)
        if validated != payload or path.stem != payload["consensus_observation_id"]:
            raise ConsensusLedgerError(f"Stored consensus record is not normalized: {path}")
        if cutoff is not None and payload["available_at"] > cutoff:
            continue
        item = dict(payload)
        item["cutoff_verified"] = cutoff is not None and payload["available_at"] <= cutoff
        records.append(item)
    return sorted(
        records,
        key=lambda item: (
            item["available_at"], item["event_id"], item["metric_id"],
            item["provider_id"], item["consensus_observation_id"],
        ),
    )
