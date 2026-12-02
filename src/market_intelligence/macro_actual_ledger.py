"""Append-only point-in-time ledger for values from verified macro releases.

The ledger accepts reviewed manual transcriptions and exact-cell HTML extraction.
It never infers publication time or backdates system availability.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlparse
import hashlib
import json
import os
import re
from typing import Any

from .macro_release_tables import parse_numeric_cell_text


ACTUAL_SCHEMA_VERSION = "macro-actual-observation/0.2.0"
LEGACY_ACTUAL_SCHEMA_VERSION = "macro-actual-observation/0.1.0"
PUBLISHER_SOURCE_IDS = {
    "BLS": "SRC-BLS-OFFICIAL-RELEASE-PAGE-2026-A",
    "BEA": "SRC-BEA-OFFICIAL-RELEASE-PAGE-2026-A",
}
_PUBLISHER_HOSTS = {"BLS": "www.bls.gov", "BEA": "www.bea.gov"}
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,191}$")
_STAGE = re.compile(r"^(INITIAL|REVISION_([1-9][0-9]*))$")


class MacroActualLedgerError(ValueError):
    """Invalid, inconsistent, or conflicting official macro actual."""


class MacroActualLedgerConflict(MacroActualLedgerError):
    """An immutable actual observation identity conflicts with stored content."""


def _timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise MacroActualLedgerError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise MacroActualLedgerError(f"{field} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise MacroActualLedgerError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _identifier(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise MacroActualLedgerError(f"{field} must be a safe non-empty identifier")
    return value


def _decimal_string(value: Any) -> str:
    if not isinstance(value, str):
        raise MacroActualLedgerError("value must be supplied as a decimal string")
    try:
        number = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise MacroActualLedgerError("value must be a finite decimal string") from exc
    if not number.is_finite():
        raise MacroActualLedgerError("value must be a finite decimal string")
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
        raise MacroActualLedgerError(f"Record is not canonical JSON: {exc}") from exc


def _validate_source(publisher: str, source_reference: str) -> None:
    if publisher not in _PUBLISHER_HOSTS:
        raise MacroActualLedgerError("publisher must be BLS or BEA")
    parsed = urlparse(source_reference)
    if (
        parsed.scheme != "https"
        or parsed.hostname != _PUBLISHER_HOSTS[publisher]
        or parsed.username
        or parsed.password
        or parsed.port
    ):
        raise MacroActualLedgerError("source_reference must use the official publisher HTTPS host")
    allowed_prefixes = {
        "BLS": ("/news.release/", "/bls/news-release/"),
        "BEA": ("/news/",),
    }[publisher]
    if not any(parsed.path.startswith(prefix) for prefix in allowed_prefixes):
        raise MacroActualLedgerError("source_reference path is outside the publisher allowlist")


def validate_macro_actual_observation(record: dict) -> dict:
    """Validate and normalize one first-print or revision observation."""
    if not isinstance(record, dict):
        raise MacroActualLedgerError("Macro actual observation must be an object")
    result = dict(record)
    schema_version = result.get("schema_version", ACTUAL_SCHEMA_VERSION)
    if schema_version not in {ACTUAL_SCHEMA_VERSION, LEGACY_ACTUAL_SCHEMA_VERSION}:
        raise MacroActualLedgerError("Unsupported macro actual schema_version")
    result["schema_version"] = schema_version

    for field in (
        "event_id", "event_version_id", "release_verification_id",
        "metric_id", "measure_definition", "unit", "reference_period",
        "publisher_release_reference_period", "seasonal_adjustment", "rate_basis", "publisher",
        "publisher_source_id", "source_reference", "extraction_method",
        "extractor_version", "source_evidence_sha256",
    ):
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise MacroActualLedgerError(f"{field} must be a non-empty string")

    for field in ("event_id", "event_version_id", "metric_id", "release_verification_id"):
        result[field] = _identifier(result[field], field)
    publisher = result["publisher"]
    if publisher not in PUBLISHER_SOURCE_IDS:
        raise MacroActualLedgerError("publisher must be BLS or BEA")
    if result["publisher_source_id"] != PUBLISHER_SOURCE_IDS[publisher]:
        raise MacroActualLedgerError("publisher_source_id does not match publisher")
    _validate_source(publisher, result["source_reference"])

    value = _decimal_string(result.get("value"))
    result["value"] = value
    if not _SHA256.fullmatch(result["source_evidence_sha256"]):
        raise MacroActualLedgerError("source_evidence_sha256 must be a lowercase SHA-256 digest")

    stage = result.get("release_stage")
    if not isinstance(stage, str):
        raise MacroActualLedgerError("release_stage must be INITIAL or REVISION_n")
    stage_match = _STAGE.fullmatch(stage)
    if not stage_match:
        raise MacroActualLedgerError("release_stage must be INITIAL or REVISION_n")
    revision_number = 0 if stage == "INITIAL" else int(stage_match.group(2))
    supplied_revision_number = result.get("revision_number", revision_number)
    if (
        isinstance(supplied_revision_number, bool)
        or not isinstance(supplied_revision_number, int)
        or supplied_revision_number != revision_number
    ):
        raise MacroActualLedgerError("revision_number conflicts with release_stage")
    result["revision_number"] = revision_number

    supersedes = result.get("supersedes_actual_observation_id")
    if revision_number == 0 and supersedes is not None:
        raise MacroActualLedgerError("INITIAL observation cannot supersede another observation")
    if revision_number > 0:
        result["supersedes_actual_observation_id"] = _identifier(
            supersedes, "supersedes_actual_observation_id"
        )

    extraction_method = result.get("extraction_method")
    supplementary_evidence_id = result.get("supplementary_evidence_id")
    if supplementary_evidence_id is not None:
        if not isinstance(supplementary_evidence_id, str) or not _SHA256.fullmatch(
            supplementary_evidence_id
        ):
            raise MacroActualLedgerError(
                "supplementary_evidence_id must be a lowercase SHA-256 identity"
            )
        if extraction_method != "PUBLISHER_HTML_TABLE_EXACT_CELL":
            raise MacroActualLedgerError(
                "supplementary_evidence_id is supported only for exact publisher table extraction"
            )
        if schema_version != ACTUAL_SCHEMA_VERSION:
            raise MacroActualLedgerError(
                "supplementary actual provenance requires macro-actual-observation/0.2.0"
            )
    if extraction_method == "MANUAL_VERIFIED_TRANSCRIPTION":
        pass
    elif extraction_method == "PUBLISHER_HTML_TABLE_EXACT_CELL":
        for field in (
            "table_id", "table_fingerprint", "row_label",
            "column_header", "raw_cell_text", "extractor_version",
        ):
            if not isinstance(result.get(field), str) or not result[field]:
                raise MacroActualLedgerError(f"{field} is required for exact table extraction")
        if not re.fullmatch(r"tbl_[0-9]{3,6}_[a-f0-9]{16}", result["table_id"]):
            raise MacroActualLedgerError("table_id is invalid")
        if "table_caption" in result and not isinstance(result["table_caption"], str):
            raise MacroActualLedgerError("table_caption must be a string when supplied")
        if not _SHA256.fullmatch(result["table_fingerprint"]):
            raise MacroActualLedgerError("table_fingerprint must be a SHA-256 digest")
        for field in ("table_ordinal", "row_index", "column_index", "header_row_index"):
            number = result.get(field)
            if isinstance(number, bool) or not isinstance(number, int) or number < 0:
                raise MacroActualLedgerError(f"{field} must be a non-negative integer")
        if result["table_ordinal"] < 1:
            raise MacroActualLedgerError("table_ordinal must be positive")
        expected_table_id = f"tbl_{result['table_ordinal']:03d}_{result['table_fingerprint'][:16]}"
        if result["table_id"] != expected_table_id:
            raise MacroActualLedgerError("table_id does not match its ordinal and fingerprint")
        if result.get("numeric_prefix") not in {"", "$"}:
            raise MacroActualLedgerError("numeric_prefix is unsupported")
        if result.get("numeric_suffix") not in {"", "%"}:
            raise MacroActualLedgerError("numeric_suffix is unsupported")
        if _decimal_string(result["value"]) != result["value"]:
            raise MacroActualLedgerError("extracted value must be normalized as a decimal string")
        parsed_value, parsed_prefix, parsed_suffix = parse_numeric_cell_text(result["raw_cell_text"])
        if (
            parsed_value != result["value"]
            or parsed_prefix != result["numeric_prefix"]
            or parsed_suffix != result["numeric_suffix"]
        ):
            raise MacroActualLedgerError("extracted value or affixes do not match the raw publisher table cell")
    else:
        raise MacroActualLedgerError("Unsupported macro actual extraction_method")
    if result.get("epistemic_class", "OBSERVATION") != "OBSERVATION":
        raise MacroActualLedgerError("Official actual values must have OBSERVATION epistemic class")
    result["epistemic_class"] = "OBSERVATION"

    first_seen_at = _timestamp(result.get("first_seen_at"), "first_seen_at")
    available_at = _timestamp(result.get("available_at"), "available_at")
    if available_at != first_seen_at:
        raise MacroActualLedgerError("available_at must equal first_seen_at")
    if result.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
        raise MacroActualLedgerError("availability_basis must be FIRST_OBSERVED_BY_SYSTEM")
    result["first_seen_at"] = first_seen_at
    result["available_at"] = available_at

    forbidden = {"cutoff_verified", "point_in_time_eligible", "actual_published_at"}
    supplied = sorted(forbidden.intersection(result))
    if supplied:
        raise MacroActualLedgerError(
            "system-derived or unverified publication fields cannot be supplied: "
            + ", ".join(supplied)
        )

    supplied_id = result.pop("actual_observation_id", None)
    digest = hashlib.sha256(_canonical(result)).hexdigest()
    generated_id = f"actual_{digest[:32]}"
    if supplied_id is not None and supplied_id != generated_id:
        raise MacroActualLedgerError("actual_observation_id does not match normalized record content")
    result["actual_observation_id"] = generated_id
    return result


def _read_envelope(path: Path) -> dict:
    try:
        envelope = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MacroActualLedgerError(f"Cannot read macro actual record {path}: {exc}") from exc
    if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
        raise MacroActualLedgerError(f"Malformed macro actual ledger envelope: {path}")
    expected = hashlib.sha256(_canonical(envelope["payload"])).hexdigest()
    if envelope.get("payload_sha256") != expected:
        raise MacroActualLedgerError(f"Macro actual ledger payload hash mismatch: {path}")
    return envelope["payload"]


def load_macro_actual_observations(
    root: str | Path,
    *,
    as_of: str | datetime | None = None,
) -> list[dict]:
    """Load immutable actuals at a cutoff and validate their revision chains."""
    root = Path(root)
    if root.is_symlink():
        raise MacroActualLedgerError("Macro actual ledger root cannot be a symlink")
    if not root.exists():
        return []
    if not root.is_dir():
        raise MacroActualLedgerError("Macro actual ledger root must be a directory")
    if isinstance(as_of, datetime):
        cutoff = _timestamp(as_of.isoformat(), "as_of")
    elif as_of is not None:
        cutoff = _timestamp(as_of, "as_of")
    else:
        cutoff = None

    records = []
    for path in sorted(root.glob("*.json")):
        if path.is_symlink() or not path.is_file():
            raise MacroActualLedgerError(f"Unsafe macro actual ledger entry: {path}")
        payload = _read_envelope(path)
        validated = validate_macro_actual_observation(payload)
        if validated != payload or path.stem != payload["actual_observation_id"]:
            raise MacroActualLedgerError(f"Stored macro actual record is not normalized: {path}")
        if cutoff is None or payload["available_at"] <= cutoff:
            item = dict(payload)
            item["cutoff_verified"] = cutoff is not None and payload["available_at"] <= cutoff
            records.append(item)

    by_id = {item["actual_observation_id"]: item for item in records}
    if len(by_id) != len(records):
        raise MacroActualLedgerError("Duplicate macro actual observation identity")
    stage_keys = set()
    for item in records:
        key = (
            item["publisher"], item["metric_id"], item["reference_period"],
            item["seasonal_adjustment"], item["rate_basis"], item["release_stage"],
        )
        if key in stage_keys:
            raise MacroActualLedgerError("Multiple actual observations exist for the same release stage")
        stage_keys.add(key)
        revision = item["revision_number"]
        if revision == 0:
            continue
        previous_id = item["supersedes_actual_observation_id"]
        previous = by_id.get(previous_id)
        if previous is None:
            raise MacroActualLedgerError(
                "Revision chain predecessor is missing or not available at the requested cutoff"
            )
        if previous["revision_number"] != revision - 1:
            raise MacroActualLedgerError("Revision must supersede the immediately preceding revision")
        dimensions = (
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "publisher", "publisher_source_id",
        )
        if any(previous[field] != item[field] for field in dimensions):
            raise MacroActualLedgerError("Revision changes the identity or semantics of the actual series")
        if previous["available_at"] >= item["available_at"]:
            raise MacroActualLedgerError("Revision must become available after its predecessor")

    return sorted(
        records,
        key=lambda item: (
            item["available_at"], item["event_id"], item["metric_id"],
            item["revision_number"], item["actual_observation_id"],
        ),
    )


def record_macro_actual_observation(root: str | Path, record: dict) -> Path:
    """Persist one immutable actual and assign first-seen availability locally."""
    if not isinstance(record, dict):
        raise MacroActualLedgerError("Macro actual observation must be an object")
    reserved = {"first_seen_at", "available_at", "availability_basis"}
    supplied = sorted(reserved.intersection(record))
    if supplied:
        raise MacroActualLedgerError(
            "system-assigned availability fields cannot be supplied: " + ", ".join(supplied)
        )
    root = Path(root)
    if root.exists() and root.is_symlink():
        raise MacroActualLedgerError("Macro actual ledger root cannot be a symlink")
    existing = load_macro_actual_observations(root)
    first_seen = datetime.now(timezone.utc)
    predecessor_id = record.get("supersedes_actual_observation_id")
    predecessor = next((item for item in existing
                        if item["actual_observation_id"] == predecessor_id), None)
    if predecessor is not None:
        predecessor_seen = datetime.fromisoformat(
            _timestamp(predecessor["first_seen_at"], "predecessor.first_seen_at").replace("Z", "+00:00")
        )
        first_seen = max(first_seen, predecessor_seen + timedelta(microseconds=1))
    first_seen_at = first_seen.isoformat()
    prepared = {
        **record,
        "first_seen_at": first_seen_at,
        "available_at": first_seen_at,
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
    }
    validated = validate_macro_actual_observation(prepared)
    root.mkdir(parents=True, exist_ok=True)
    stage_match = [
        item for item in existing
        if (
            item["publisher"], item["metric_id"], item["reference_period"],
            item["seasonal_adjustment"], item["rate_basis"], item["release_stage"],
        ) == (
            validated["publisher"], validated["metric_id"], validated["reference_period"],
            validated["seasonal_adjustment"], validated["rate_basis"], validated["release_stage"],
        )
    ]
    destination = root / f"{validated['actual_observation_id']}.json"
    envelope = {
        "payload": validated,
        "payload_sha256": hashlib.sha256(_canonical(validated)).hexdigest(),
    }
    if destination.exists():
        current = _read_envelope(destination)
        if _canonical(current) == _canonical(validated):
            return destination
        raise MacroActualLedgerConflict("Immutable macro actual identity conflicts with stored content")
    if stage_match:
        raise MacroActualLedgerConflict("A record already exists for this event metric release stage")

    if validated["revision_number"] == 0:
        if any(
            item["publisher"] == validated["publisher"]
            and item["metric_id"] == validated["metric_id"]
            and item["reference_period"] == validated["reference_period"]
            and item["seasonal_adjustment"] == validated["seasonal_adjustment"]
            and item["rate_basis"] == validated["rate_basis"]
            for item in existing
        ):
            raise MacroActualLedgerConflict("INITIAL actual already exists; use the next revision stage")
    else:
        predecessor = next(
            (
                item for item in existing
                if item["actual_observation_id"] == validated["supersedes_actual_observation_id"]
            ),
            None,
        )
        if predecessor is None:
            raise MacroActualLedgerError("Revision predecessor does not exist in the local ledger")
        if predecessor["revision_number"] != validated["revision_number"] - 1:
            raise MacroActualLedgerError("Revision must supersede the immediately preceding revision")
        dimensions = (
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "publisher", "publisher_source_id",
        )
        if any(predecessor[field] != validated[field] for field in dimensions):
            raise MacroActualLedgerError("Revision changes the identity or semantics of the actual series")
        if predecessor["available_at"] >= validated["available_at"]:
            raise MacroActualLedgerError("Revision must become available after its predecessor")

    try:
        with destination.open("xb") as stream:
            stream.write(_canonical(envelope))
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError as exc:
        raise MacroActualLedgerConflict("Macro actual record appeared concurrently") from exc
    except OSError as exc:
        raise MacroActualLedgerError(f"Cannot persist macro actual observation {destination}: {exc}") from exc
    return destination
