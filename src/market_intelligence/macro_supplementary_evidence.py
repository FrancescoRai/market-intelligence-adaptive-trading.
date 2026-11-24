"""Append-only evidence archive for official supplementary macro release pages.

A supplementary page is linked to a parent verified release, but is not itself
promoted to a separately verified release. Its official-source relationship
requires explicit human review and exact visible-page markers.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import hashlib
import json
import os
import re
import uuid
import urllib.parse

from .release_verification import (
    PUBLISHERS,
    ReleaseVerificationError,
    _canonical,
    _iso_utc,
    _validate_source,
    _visible_text,
    load_release_verification,
)

SCHEMA_VERSION = "macro-supplementary-release-evidence/0.1.0"
MAX_EVIDENCE_BYTES = 4 * 1024 * 1024
_ROLES = {"SUPPLEMENTARY_RELEASE_TABLE", "SUPPLEMENTARY_RELEASE_DOCUMENT"}
_SHA256 = re.compile(r"^[a-f0-9]{64}$")


class SupplementaryReleaseEvidenceError(ValueError):
    """Invalid or inconsistent supplementary publisher evidence."""


def _validate_parent(parent: dict[str, Any]) -> None:
    if not isinstance(parent, dict):
        raise SupplementaryReleaseEvidenceError("parent release verification must be an object")
    if (
        parent.get("schema_version") != "macro-release-verification/0.2.0"
        or parent.get("verification_status") != "VERIFIED_PUBLISHED"
        or parent.get("public_data_eligible") is not True
        or parent.get("event_version_link_status") not in {
            "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED",
        }
    ):
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence requires a public verified parent release with explicit event-version identity"
        )
    for field in (
        "verification_id", "event_id", "event_version_id", "publisher",
        "publisher_source_id", "reference_period", "available_at",
    ):
        if not isinstance(parent.get(field), str) or not parent[field]:
            raise SupplementaryReleaseEvidenceError(
                f"parent release verification {field} is required"
            )


def _validate_metadata(metadata: dict[str, Any], parent: dict[str, Any]) -> dict[str, str]:
    if not isinstance(metadata, dict):
        raise SupplementaryReleaseEvidenceError("supplementary evidence metadata must be an object")
    required = (
        "source_url", "evidence_role", "expected_page_title",
        "expected_reference_period_label", "expected_page_marker",
    )
    missing = [
        field for field in required
        if not isinstance(metadata.get(field), str) or not metadata[field].strip()
    ]
    if missing:
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence metadata is missing: " + ", ".join(missing)
        )
    role = metadata["evidence_role"]
    if role not in _ROLES:
        raise SupplementaryReleaseEvidenceError("unsupported supplementary evidence_role")
    source_url = metadata["source_url"]
    try:
        _validate_source(parent["publisher"], source_url)
    except ReleaseVerificationError as exc:
        raise SupplementaryReleaseEvidenceError(str(exc)) from exc
    parent_url = urllib.parse.urlsplit(parent.get("source_url", ""))
    supplementary_url = urllib.parse.urlsplit(source_url)
    if (
        parent_url.hostname == supplementary_url.hostname
        and parent_url.path.rstrip("/") == supplementary_url.path.rstrip("/")
    ):
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence must reference a separate publisher page"
        )
    return {field: metadata[field].strip() for field in required}


def _validate_page(payload: bytes, metadata: dict[str, str]) -> None:
    if not isinstance(payload, bytes) or not payload or len(payload) > MAX_EVIDENCE_BYTES:
        raise SupplementaryReleaseEvidenceError(
            "supplementary publisher HTML must be non-empty and no larger than 4 MiB"
        )
    try:
        visible = _visible_text(payload)
    except ReleaseVerificationError as exc:
        raise SupplementaryReleaseEvidenceError(str(exc)) from exc
    for field in (
        "expected_page_title", "expected_reference_period_label", "expected_page_marker",
    ):
        if metadata[field].casefold() not in visible.casefold():
            raise SupplementaryReleaseEvidenceError(
                f"supplementary publisher page does not contain {field} exactly"
            )


def _record_identity(record: dict[str, Any]) -> str:
    return hashlib.sha256(
        _canonical({key: value for key, value in record.items()
                    if key != "supplementary_evidence_id"})
    ).hexdigest()


def record_supplementary_release_evidence(
    root: str | Path,
    *,
    parent_verification: dict[str, Any],
    payload: bytes,
    metadata: dict[str, Any],
) -> Path:
    """Persist a locally captured official page linked to one verified release."""
    _validate_parent(parent_verification)
    normalized = _validate_metadata(metadata, parent_verification)
    _validate_page(payload, normalized)

    first_seen_dt = datetime.now(timezone.utc)
    parent_available = _iso_utc(parent_verification["available_at"], "parent release available_at")
    if first_seen_dt.astimezone(timezone.utc) < parent_available:
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence cannot be first-seen before its parent release"
        )
    first_seen = first_seen_dt.isoformat()
    record = {
        "schema_version": SCHEMA_VERSION,
        "parent_release_verification_id": parent_verification["verification_id"],
        "event_id": parent_verification["event_id"],
        "event_version_id": parent_verification["event_version_id"],
        "publisher": parent_verification["publisher"],
        "publisher_source_id": parent_verification["publisher_source_id"],
        "parent_reference_period": parent_verification["reference_period"],
        **normalized,
        "source_review_status": "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT",
        "linkage_basis": "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID",
        "first_seen_at": first_seen,
        "available_at": first_seen,
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "evidence_sha256": hashlib.sha256(payload).hexdigest(),
        "evidence_bytes": len(payload),
    }
    record["supplementary_evidence_id"] = _record_identity(record)

    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink() or not root.is_dir():
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence root must be a real directory, not a symlink"
        )
    destination = root / record["supplementary_evidence_id"]
    if destination.exists():
        existing, existing_payload = load_supplementary_release_evidence(
            destination, parent_verification=parent_verification
        )
        if existing == record and existing_payload == payload:
            return destination
        raise SupplementaryReleaseEvidenceError(
            "immutable supplementary evidence identity already exists with different content"
        )

    staging = root / f".staging-{uuid.uuid4().hex}"
    staging.mkdir(mode=0o700)
    try:
        raw_path = staging / "source.html"
        record_path = staging / "evidence.json"
        with raw_path.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        with record_path.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staging, destination)
        try:
            descriptor = os.open(root, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        except OSError:
            pass
    finally:
        if staging.exists():
            for item in staging.iterdir():
                item.unlink(missing_ok=True)
            staging.rmdir()
    return destination


def load_supplementary_release_evidence(
    directory: str | Path,
    *,
    parent_verification: dict[str, Any],
) -> tuple[dict[str, Any], bytes]:
    """Load and revalidate the immutable record, parent linkage and raw page."""
    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise SupplementaryReleaseEvidenceError(
            f"unsafe supplementary evidence directory: {directory}"
        )
    record_path = directory / "evidence.json"
    raw_path = directory / "source.html"
    if record_path.is_symlink() or raw_path.is_symlink():
        raise SupplementaryReleaseEvidenceError("supplementary evidence files cannot be symlinks")
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
        payload = raw_path.read_bytes()
    except (OSError, json.JSONDecodeError) as exc:
        raise SupplementaryReleaseEvidenceError(
            f"cannot read supplementary evidence record: {directory}"
        ) from exc
    _validate_parent(parent_verification)
    if not isinstance(record, dict) or record.get("schema_version") != SCHEMA_VERSION:
        raise SupplementaryReleaseEvidenceError("unsupported supplementary evidence schema")
    metadata = _validate_metadata(record, parent_verification)
    _validate_page(payload, metadata)
    if (
        record.get("parent_release_verification_id") != parent_verification["verification_id"]
        or record.get("event_id") != parent_verification["event_id"]
        or record.get("event_version_id") != parent_verification["event_version_id"]
        or record.get("publisher") != parent_verification["publisher"]
        or record.get("publisher_source_id") != parent_verification["publisher_source_id"]
        or record.get("parent_reference_period") != parent_verification["reference_period"]
    ):
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence conflicts with its parent release identity"
        )
    if record.get("source_review_status") != "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT":
        raise SupplementaryReleaseEvidenceError("supplementary evidence review status is invalid")
    if record.get("linkage_basis") != "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID":
        raise SupplementaryReleaseEvidenceError("supplementary evidence linkage basis is invalid")
    first_seen = _iso_utc(record.get("first_seen_at"), "supplementary first_seen_at")
    available = _iso_utc(record.get("available_at"), "supplementary available_at")
    if first_seen != available or record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence availability must be assigned at first system observation"
        )
    parent_available = _iso_utc(parent_verification["available_at"], "parent release available_at")
    if first_seen < parent_available:
        raise SupplementaryReleaseEvidenceError(
            "supplementary evidence cannot be first-seen before its parent release"
        )
    if record.get("evidence_sha256") != hashlib.sha256(payload).hexdigest():
        raise SupplementaryReleaseEvidenceError("supplementary raw evidence hash mismatch")
    if record.get("evidence_bytes") != len(payload):
        raise SupplementaryReleaseEvidenceError("supplementary raw evidence byte count mismatch")
    identity = record.get("supplementary_evidence_id")
    if (
        not isinstance(identity, str) or not _SHA256.fullmatch(identity)
        or identity != _record_identity(record) or directory.name != identity
    ):
        raise SupplementaryReleaseEvidenceError("supplementary evidence identity mismatch")
    return record, payload


def load_supplementary_release_evidences(
    root: str | Path,
    *,
    verification_root: str | Path,
    as_of: str | datetime | None = None,
) -> list[dict[str, Any]]:
    """Load supplementary records whose first-seen time is within an explicit cutoff."""
    root = Path(root)
    verification_root = Path(verification_root)
    if root.is_symlink() or verification_root.is_symlink():
        raise SupplementaryReleaseEvidenceError("supplementary evidence roots cannot be symlinks")
    if not root.exists():
        return []
    if not root.is_dir() or not verification_root.is_dir():
        raise SupplementaryReleaseEvidenceError("supplementary evidence roots must be directories")
    cutoff = None
    if isinstance(as_of, datetime):
        if as_of.tzinfo is None or as_of.utcoffset() is None:
            raise SupplementaryReleaseEvidenceError("as_of must be timezone-aware")
        cutoff = as_of.astimezone(timezone.utc)
    elif as_of is not None:
        cutoff = _iso_utc(as_of, "as_of")

    records = []
    for directory in sorted(root.iterdir()):
        if directory.name.startswith(".staging-"):
            continue
        if directory.is_symlink() or not directory.is_dir():
            raise SupplementaryReleaseEvidenceError(
                f"unsafe supplementary evidence entry: {directory}"
            )
        record_path = directory / "evidence.json"
        try:
            envelope = json.loads(record_path.read_text(encoding="utf-8"))
            parent_id = envelope.get("parent_release_verification_id")
        except (OSError, json.JSONDecodeError, AttributeError) as exc:
            raise SupplementaryReleaseEvidenceError(
                f"cannot resolve supplementary evidence parent: {directory}"
            ) from exc
        if not isinstance(parent_id, str) or not _SHA256.fullmatch(parent_id):
            raise SupplementaryReleaseEvidenceError("supplementary parent release ID is invalid")
        parent = load_release_verification(verification_root / parent_id)
        record, _ = load_supplementary_release_evidence(
            directory, parent_verification=parent
        )
        first_seen = _iso_utc(record["first_seen_at"], "supplementary first_seen_at")
        if cutoff is None or first_seen <= cutoff:
            records.append(record)
    return sorted(
        records,
        key=lambda item: (
            item["first_seen_at"], item["event_id"], item["supplementary_evidence_id"]
        ),
    )
