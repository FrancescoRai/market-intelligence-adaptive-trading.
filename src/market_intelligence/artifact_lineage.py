"""Artifact lineage manifest for context -> scenarios -> review snapshots.

Append-only, content-addressed JSON manifests. This records artifact linkage; it
does not assert that an artifact is correct, predictive or operationally ready.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

SCHEMA = "market-artifact-lineage/0.1.0"
ROLES = {"raw_data", "context", "scenario", "review", "forecast", "decision", "risk", "other"}


def _canonical(payload: dict) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_lineage_manifest(*, instrument: str, as_of: str, artifacts: list[dict], upstream_manifest_hash: str | None = None) -> dict:
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument required")
    cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError("non-empty artifacts list required")
    entries, ids = [], set()
    for item in artifacts:
        if not isinstance(item, dict):
            raise ValueError("artifact entries must be objects")
        artifact_id, role, path = item.get("artifact_id"), item.get("role"), item.get("path")
        if not isinstance(artifact_id, str) or not artifact_id.strip() or artifact_id in ids:
            raise ValueError("artifact_id must be unique and non-empty")
        if role not in ROLES:
            raise ValueError(f"unsupported artifact role: {role}")
        if not isinstance(path, str) or not path.strip():
            raise ValueError("artifact path required")
        p = Path(path).resolve()
        exists = p.is_file()
        entries.append({"artifact_id": artifact_id, "role": role, "path": str(p),
            "sha256": file_sha256(p) if exists else None, "size_bytes": p.stat().st_size if exists else None,
            "exists": exists, "parent_artifact_ids": item.get("parent_artifact_ids", []),
            "schema_version": item.get("schema_version"), "observed_at": item.get("observed_at")})
        ids.add(artifact_id)
    for entry in entries:
        parents = entry["parent_artifact_ids"]
        if not isinstance(parents, list) or any(parent not in ids for parent in parents):
            raise ValueError(f"invalid parent references for {entry['artifact_id']}")
        if entry["artifact_id"] in parents:
            raise ValueError("artifact cannot be its own parent")
    body = {"schema_version": SCHEMA, "instrument": instrument, "as_of": cutoff.astimezone(timezone.utc).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(), "upstream_manifest_hash": upstream_manifest_hash,
        "artifacts": entries, "limitations": ["Manifest proves recorded hashes and links only, not semantic correctness or predictive value."]}
    body["manifest_hash"] = hashlib.sha256(_canonical(body)).hexdigest()
    return body


def verify_lineage_manifest(manifest: dict, *, verify_files: bool = True) -> dict:
    if not isinstance(manifest, dict) or manifest.get("schema_version") != SCHEMA:
        raise ValueError("unsupported lineage manifest")
    body = dict(manifest)
    expected = body.pop("manifest_hash", None)
    actual = hashlib.sha256(_canonical(body)).hexdigest()
    if not isinstance(expected, str) or actual != expected:
        raise ValueError("lineage manifest hash mismatch")
    entries = manifest.get("artifacts")
    if not isinstance(entries, list) or not entries:
        raise ValueError("artifacts must be a non-empty list")
    known_ids = []
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("artifact entries must be objects")
        aid, role, path, parents = item.get("artifact_id"), item.get("role"), item.get("path"), item.get("parent_artifact_ids")
        if not isinstance(aid, str) or not aid.strip() or aid in known_ids:
            raise ValueError("duplicate or malformed artifact ids")
        if role not in ROLES or not isinstance(path, str) or not path.strip():
            raise ValueError("invalid artifact role or path")
        if not isinstance(parents, list) or any(not isinstance(parent, str) for parent in parents):
            raise ValueError("parent_artifact_ids must be a string list")
        if aid in parents:
            raise ValueError("artifact cannot be its own parent")
        digest = item.get("sha256")
        if digest is not None and (not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest)):
            raise ValueError("invalid artifact sha256")
        known_ids.append(aid)
    known = set(known_ids)
    checks = []
    for entry in entries:
        if any(parent not in known for parent in entry["parent_artifact_ids"]):
            raise ValueError(f"unknown parent reference in {entry.get('artifact_id')}")
        if verify_files:
            path = Path(entry["path"])
            exists = path.is_file()
            metadata_match = exists == (entry.get("exists") is True)
            hash_match = exists and entry.get("sha256") is not None and file_sha256(path) == entry["sha256"]
            size_match = exists and isinstance(entry.get("size_bytes"), int) and path.stat().st_size == entry["size_bytes"]
            checks.append({"artifact_id": entry["artifact_id"], "exists": exists,
                "metadata_match": metadata_match, "hash_match": hash_match, "size_match": size_match})
    return {"valid": True, "manifest_hash_valid": True, "artifact_checks": checks,
        "files_valid": all(item["exists"] and item["metadata_match"] and item["hash_match"] and item["size_match"] for item in checks) if verify_files else None}
