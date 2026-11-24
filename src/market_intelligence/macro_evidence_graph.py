"""Point-in-time graph for macro observations and deterministic derived features.

This graph is deliberately separate from instrument/timeframe price-action graphs:
macro series are daily context, not intraday votes or directional trade signals.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
from typing import Any

from .macro_data import stable_observation_id


MACRO_GRAPH_SCHEMA_VERSION = "macro-evidence-graph/0.2.0"


def _timestamp(value: Any, field_name: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field_name} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _node_id(kind: str, identity: str) -> str:
    digest = hashlib.sha256(f"{kind}:{identity}".encode("utf-8")).hexdigest()
    return f"macro_ev_{digest[:24]}"


def build_macro_evidence_graph(context: dict[str, Any]) -> dict[str, Any]:
    """Build observation/calculation nodes and explicit DERIVED_FROM edges."""
    if not isinstance(context, dict):
        raise ValueError("macro context must be an object")
    as_of = _timestamp(context.get("as_of"), "as_of")
    observations = context.get("source_observations")
    features = context.get("features")
    if not isinstance(observations, list) or not isinstance(features, list):
        raise ValueError("macro context must contain source_observations and features lists")

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    observation_nodes_by_version: dict[str, dict[str, Any]] = {}
    observation_nodes_by_stable_id: dict[str, list[dict[str, Any]]] = {}
    series_counts: dict[str, int] = {}

    for record in observations:
        if not isinstance(record, dict):
            raise ValueError("macro source observations must be objects")
        identity = record.get("observation_id")
        if not isinstance(identity, str) or not identity:
            raise ValueError("macro observation_id is required")
        if identity != stable_observation_id(record):
            raise ValueError("macro observation identity does not match its source fields")
        version_identity = record.get("observation_version_id", identity)
        if not isinstance(version_identity, str) or not version_identity:
            raise ValueError("macro observation_version_id must be a non-empty string")
        if "observation_version_id" in record:
            expected_version_identity = hashlib.sha256(
                f"{identity}:{record.get('available_at')}".encode("utf-8")
            ).hexdigest()
            if version_identity != expected_version_identity:
                raise ValueError("macro observation version identity does not match availability")
        if version_identity in observation_nodes_by_version:
            raise ValueError(f"duplicate macro observation_id/version identity: {version_identity}")
        if record.get("epistemic_class") != "OBSERVATION":
            raise ValueError("macro source node must have OBSERVATION epistemic class")
        if record.get("point_in_time_eligible") is not True:
            raise ValueError("macro source observation is not point-in-time eligible")
        available_at = _timestamp(record.get("available_at"), "observation available_at")
        if available_at > as_of:
            raise ValueError("macro context contains an observation after as_of")
        if _timestamp(record.get("retrieved_at"), "observation retrieved_at") < available_at:
            raise ValueError("macro observation available_at is later than retrieved_at")
        temporal_status = record.get("temporal_integrity_status")
        availability_basis = record.get("availability_basis")
        if temporal_status == "FIRST_SEEN_SNAPSHOT_ONLY":
            if availability_basis != "FIRST_OBSERVED_BY_SYSTEM":
                raise ValueError("first-seen macro observation has an invalid availability_basis")
        elif temporal_status == "PUBLICATION_TIME_VERIFIED":
            if availability_basis != "SOURCE_PUBLICATION_TIME" or not record.get("published_at"):
                raise ValueError("publication-verified macro observation lacks verified publication metadata")
            published_at = _timestamp(record["published_at"], "observation published_at")
            if published_at > available_at:
                raise ValueError("macro observation available_at precedes published_at")
        else:
            raise ValueError("macro observation temporal integrity is not eligible")
        try:
            observation_date = date.fromisoformat(record["observation_date"])
            value = Decimal(str(record["value"]))
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("macro observation date/value is invalid") from exc
        if not value.is_finite():
            raise ValueError("macro observation value must be finite")
        if not all(isinstance(record.get(key), str) and record[key] for key in (
            "source_id", "series_id", "unit",
        )):
            raise ValueError("macro observation source_id, series_id and unit are required")

        node = {
            "node_id": _node_id("observation", version_identity),
            "node_type": "MACRO_OBSERVATION",
            "source_collection": "macro_observations",
            "source_identity": version_identity,
            "instrument": "US_MACRO",
            "timeframe": "DAILY",
            "event_time": observation_date.isoformat(),
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": record["source_id"],
            "detector_version": record.get("schema_version", "UNKNOWN"),
            "payload": {
                "observation_id": identity,
                "observation_version_id": version_identity,
                "source_id": record["source_id"],
                "series_id": record["series_id"],
                "observation_date": observation_date.isoformat(),
                "value": str(value),
                "unit": record["unit"],
                "available_at": available_at.isoformat(),
                "published_at": record.get("published_at"),
                "availability_basis": record.get("availability_basis"),
                "temporal_integrity_status": record["temporal_integrity_status"],
                "source_record_id": record.get("source_record_id"),
                "source_record_updated_at_raw": record.get("source_record_updated_at_raw"),
            },
        }
        observation_nodes_by_version[version_identity] = node
        observation_nodes_by_stable_id.setdefault(identity, []).append(node)
        nodes.append(node)
        series_counts[record["series_id"]] = series_counts.get(record["series_id"], 0) + 1

    release_verifications = context.get("release_verifications", [])
    if not isinstance(release_verifications, list):
        raise ValueError("macro release_verifications must be a list")
    release_verification_ids: set[str] = set()
    release_verification_nodes = 0
    non_public_release_verifications = 0
    for record in release_verifications:
        if not isinstance(record, dict):
            raise ValueError("macro release verification records must be objects")
        verification_id = record.get("verification_id")
        event_id = record.get("event_id")
        source_id = record.get("publisher_source_id")
        if not all(isinstance(value, str) and value for value in (
            verification_id, event_id, source_id,
        )):
            raise ValueError("macro release verification identity and publisher source are required")
        if verification_id in release_verification_ids:
            raise ValueError("duplicate macro release verification identity")
        release_verification_ids.add(verification_id)
        if record.get("verification_status") not in {
            "VERIFIED_PUBLISHED", "EMBARGOED_OR_EARLY_ACCESS", "NOT_YET_OBSERVED",
            "SCHEDULE_MISMATCH", "SOURCE_UNAVAILABLE", "INSUFFICIENT_EVIDENCE",
        }:
            raise ValueError("macro release verification status is unsupported")
        event_version_id = record.get("event_version_id")
        event_version_link_status = record.get("event_version_link_status")
        publisher_statement_kind = record.get("publisher_statement_kind")
        verification_schema = record.get("schema_version")
        if verification_schema not in {
            "macro-release-verification/0.1.0", "macro-release-verification/0.2.0",
        }:
            raise ValueError("macro release verification schema version is unsupported")
        if verification_schema == "macro-release-verification/0.2.0":
            if not isinstance(event_version_id, str) or not event_version_id:
                raise ValueError("macro release verification event_version_id is required")
            if event_version_link_status not in {
                "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED", "UNLINKED",
            }:
                raise ValueError("macro release verification event version linkage is invalid")
            if event_version_link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION" and not (
                isinstance(record.get("event_version_source_id"), str)
                and record["event_version_source_id"]
            ):
                raise ValueError("verified event version linkage requires event_version_source_id")
            if publisher_statement_kind not in {
                "EMBARGO_NOTICE", "RELEASE_STATEMENT", "NONE",
            }:
                raise ValueError("macro release publisher statement kind is invalid")
            if record.get("public_data_eligible") is True and publisher_statement_kind == "NONE":
                raise ValueError("publicly eligible release requires a publisher statement classification")
        else:
            event_version_id = None
            event_version_link_status = "LEGACY_UNLINKED"
            publisher_statement_kind = "LEGACY_UNCLASSIFIED"
        first_seen_at = _timestamp(record.get("first_seen_at"), "release first_seen_at")
        if first_seen_at > as_of:
            raise ValueError("macro context contains a release verification after as_of")
        if record.get("actual_published_at") is not None:
            raise ValueError("release verification cannot infer actual_published_at")
        evidence_hash = record.get("evidence_sha256")
        if not isinstance(evidence_hash, str) or len(evidence_hash) != 64 or any(
            character not in "0123456789abcdef" for character in evidence_hash
        ):
            raise ValueError("macro release verification evidence hash is invalid")
        if record.get("public_data_eligible") is not True:
            if record.get("available_at") is not None:
                raise ValueError("non-public release verification cannot have available_at")
            non_public_release_verifications += 1
            continue
        if record.get("verification_status") != "VERIFIED_PUBLISHED":
            raise ValueError("publicly eligible release verification must be VERIFIED_PUBLISHED")
        available_at = _timestamp(record.get("available_at"), "release available_at")
        if available_at > as_of or available_at != first_seen_at:
            raise ValueError("release verification availability must equal first_seen_at and be <= as_of")
        declared_at = record.get("publisher_declared_release_at")
        if declared_at is not None and _timestamp(
            declared_at, "publisher_declared_release_at"
        ) > available_at:
            raise ValueError("release verification was observed before publisher-declared release time")
        source_url = record.get("source_url")
        if not isinstance(source_url, str) or not source_url.startswith("https://"):
            raise ValueError("macro release verification source_url must be HTTPS")
        event_time = declared_at or record.get("scheduled_at") or first_seen_at.isoformat()
        _timestamp(event_time, "release event_time")
        node = {
            "node_id": _node_id("release_verification", verification_id),
            "node_type": "MACRO_RELEASE_VERIFICATION",
            "source_collection": "macro_release_verifications",
            "source_identity": verification_id,
            "instrument": "US_MACRO",
            "timeframe": "EVENT",
            "event_time": event_time,
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": source_id,
            "detector_version": record.get("schema_version", "UNKNOWN"),
            "payload": {
                "verification_id": verification_id,
                "event_id": event_id,
                "event_version_id": event_version_id,
                "event_version_source_id": record.get("event_version_source_id"),
                "event_version_link_status": event_version_link_status,
                "publisher_statement_kind": publisher_statement_kind,
                "release_type": record.get("release_type"),
                "publisher": record.get("publisher"),
                "reference_period": record.get("reference_period"),
                "verification_status": record.get("verification_status"),
                "publisher_declared_release_at": declared_at,
                "first_seen_at": first_seen_at.isoformat(),
                "available_at": available_at.isoformat(),
                "actual_published_at": None,
                "source_url": source_url,
                "evidence_sha256": evidence_hash,
                "public_data_eligible": True,
            },
        }
        nodes.append(node)
        release_verification_nodes += 1

    feature_ids: set[str] = set()
    for feature in features:
        if not isinstance(feature, dict):
            raise ValueError("macro features must be objects")
        identity = feature.get("feature_id")
        if not isinstance(identity, str) or not identity or identity in feature_ids:
            raise ValueError("macro feature_id must be unique and non-empty")
        feature_ids.add(identity)
        if feature.get("epistemic_class") != "CALCULATION":
            raise ValueError("macro feature node must have CALCULATION epistemic class")
        available_at = _timestamp(feature.get("available_at"), "feature available_at")
        if available_at > as_of:
            raise ValueError("macro context contains a feature after as_of")
        try:
            observation_date = date.fromisoformat(feature["observation_date"])
            value = Decimal(str(feature["value"]))
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("macro feature date/value is invalid") from exc
        if not value.is_finite():
            raise ValueError("macro feature value must be finite")
        if not all(isinstance(feature.get(key), str) and feature[key] for key in (
            "feature_name", "unit", "formula", "schema_version",
        )):
            raise ValueError("macro feature name, unit, formula and schema_version are required")
        limitations = feature.get("limitations", [])
        if not isinstance(limitations, list) or not all(isinstance(item, str) for item in limitations):
            raise ValueError("macro feature limitations must be a string list")
        source_ids = feature.get("source_ids")
        if not isinstance(source_ids, list) or not source_ids or not all(
            isinstance(item, str) and item for item in source_ids
        ):
            raise ValueError("macro feature source_ids must be a non-empty string list")
        dependencies = feature.get("derived_from_observation_ids")
        if not isinstance(dependencies, list) or not dependencies or not all(
            isinstance(item, str) and item for item in dependencies
        ):
            raise ValueError("macro feature must declare source observation ID dependencies")
        if len(set(dependencies)) != len(dependencies):
            raise ValueError("macro feature dependencies must be unique")
        dependency_nodes = []
        for dependency_id in dependencies:
            dependency = observation_nodes_by_version.get(dependency_id)
            if dependency is None:
                stable_candidates = observation_nodes_by_stable_id.get(dependency_id, [])
                if len(stable_candidates) > 1:
                    raise ValueError(
                        f"macro feature dependency is ambiguous across observation versions: {dependency_id}"
                    )
                dependency = stable_candidates[0] if stable_candidates else None
            if dependency is None:
                raise ValueError(f"macro feature references missing observation: {dependency_id}")
            if dependency["event_time"] != observation_date.isoformat():
                raise ValueError("macro feature and dependency observation dates must match")
            if _timestamp(dependency["available_at"], "dependency available_at") > available_at:
                raise ValueError("macro feature available_at precedes a dependency")
            dependency_nodes.append(dependency)
        dependency_sources = {item["payload"]["source_id"] for item in dependency_nodes}
        if set(source_ids) != dependency_sources:
            raise ValueError("macro feature source_ids do not match dependency sources")

        node = {
            "node_id": _node_id("feature", identity),
            "node_type": "MACRO_FEATURE",
            "source_collection": "macro_features",
            "source_identity": identity,
            "instrument": "US_MACRO",
            "timeframe": "DAILY",
            "event_time": observation_date.isoformat(),
            "available_at": available_at.isoformat(),
            "epistemic_class": "CALCULATION",
            "source": ",".join(sorted(set(source_ids))),
            "detector_version": feature.get("schema_version", "UNKNOWN"),
            "payload": {
                "feature_id": identity,
                "feature_name": feature.get("feature_name"),
                "value": str(value),
                "unit": feature.get("unit"),
                "formula": feature.get("formula"),
                "dependency_group": feature.get("dependency_group"),
                "derived_from_observation_ids": sorted(dependencies),
                "limitations": list(limitations),
            },
        }
        nodes.append(node)
        for dependency in dependency_nodes:
            source_node_id = node["node_id"]
            target_node_id = dependency["node_id"]
            edge_identity = f"{source_node_id}:DERIVED_FROM:{target_node_id}"
            edges.append({
                "edge_id": _node_id("edge", edge_identity),
                "source_node_id": source_node_id,
                "target_node_id": target_node_id,
                "relation": "DERIVED_FROM",
                "basis": "EXPLICIT_OBSERVATION_ID_DEPENDENCY",
            })

    nodes.sort(key=lambda item: (item["available_at"], item["node_id"]))
    edges.sort(key=lambda item: item["edge_id"])
    return {
        "schema_version": MACRO_GRAPH_SCHEMA_VERSION,
        "scope": "US_MACRO_DAILY",
        "instrument": "US_MACRO",
        "timeframe": "DAILY",
        "as_of": as_of.isoformat(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "source_coverage": {
            "macro_observations": {
                "eligible_rows": len(observation_nodes_by_version),
                "included_nodes": len(observation_nodes_by_version),
                "series_counts": dict(sorted(series_counts.items())),
            },
            "macro_features": {
                "eligible_rows": len(feature_ids),
                "included_nodes": len(feature_ids),
            },
            "macro_release_verifications": {
                "eligible_rows": len(release_verification_ids),
                "included_nodes": release_verification_nodes,
                "not_public_eligible_rows": non_public_release_verifications,
            },
        },
        "nodes": nodes,
        "edges": edges,
        "relationship_policy": {
            "directional_interpretation": "NOT_INFERRED",
            "causality": "NOT_INFERRED",
            "feature_dependencies": "EXPLICIT_ONLY",
            "release_publication": "VERIFIED_PUBLISHER_PAGE_AND_FIRST_SEEN_AFTER_RELEASE",
        },
    }
