"""Point-in-time graph for macro observations and deterministic derived features.

This graph is deliberately separate from instrument/timeframe price-action graphs:
macro series are daily context, not intraday votes or directional trade signals.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import re
from typing import Any

from .macro_data import stable_observation_id
from .macro_release_tables import parse_numeric_cell_text


MACRO_GRAPH_SCHEMA_VERSION = "macro-evidence-graph/0.5.0"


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

    release_calendar_events = context.get("release_calendar_events", [])
    if not isinstance(release_calendar_events, list):
        raise ValueError("macro release_calendar_events must be a list")
    schedule_nodes_by_version: dict[str, dict[str, Any]] = {}
    for event in release_calendar_events:
        if not isinstance(event, dict):
            raise ValueError("macro release calendar events must be objects")
        event_id = event.get("event_id")
        event_version_id = event.get("event_version_id")
        source_id = event.get("source_id")
        if not all(isinstance(value, str) and value for value in (
            event_id, event_version_id, source_id,
        )):
            raise ValueError("macro release calendar event identity and source are required")
        if event_version_id in schedule_nodes_by_version:
            raise ValueError("duplicate macro release calendar event_version_id")
        if event.get("schema_version") != "economic-release-event/0.1.0":
            raise ValueError("macro release calendar event schema is unsupported")
        if event.get("epistemic_class") != "OBSERVATION":
            raise ValueError("macro release calendar event must be an OBSERVATION")
        if event.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
            raise ValueError("macro release calendar event availability basis is invalid")
        available_at = _timestamp(event.get("available_at"), "release calendar available_at")
        scheduled_at = _timestamp(event.get("scheduled_at"), "release calendar scheduled_at")
        if available_at > as_of:
            raise ValueError("macro context contains a release calendar version after as_of")
        if _timestamp(event.get("retrieved_at"), "release calendar retrieved_at") < available_at:
            raise ValueError("release calendar available_at is later than retrieved_at")
        node = {
            "node_id": _node_id("release_schedule_version", event_version_id),
            "node_type": "MACRO_RELEASE_SCHEDULE_VERSION",
            "source_collection": "macro_release_calendar",
            "source_identity": event_version_id,
            "instrument": "US_MACRO",
            "timeframe": "EVENT",
            "event_time": scheduled_at.isoformat(),
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": source_id,
            "detector_version": event.get("schema_version", "UNKNOWN"),
            "payload": {
                "event_id": event_id,
                "event_version_id": event_version_id,
                "event_code": event.get("event_code"),
                "event_title": event.get("event_title"),
                "reference_period": event.get("reference_period"),
                "scheduled_at": scheduled_at.isoformat(),
                "available_at": available_at.isoformat(),
                "source_id": source_id,
                "schedule_source_url": event.get("schedule_source_url"),
                "event_status": event.get("event_status"),
            },
        }
        schedule_nodes_by_version[event_version_id] = node
        nodes.append(node)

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
        if event_version_link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION":
            schedule_node = schedule_nodes_by_version.get(event_version_id)
            if schedule_node is None:
                raise ValueError("verified release event version is missing from the point-in-time calendar graph")
            if (
                schedule_node["payload"]["event_id"] != event_id
                or schedule_node["payload"]["source_id"] != record.get("event_version_source_id")
            ):
                raise ValueError("verified release event version conflicts with calendar graph identity")
            if _timestamp(schedule_node["available_at"], "release schedule version available_at") > available_at:
                raise ValueError("release verification references a calendar version not yet available at first_seen_at")
            edges.append({
                "edge_id": _node_id(
                    "edge",
                    f"{node['node_id']}:VERIFIES_EVENT_VERSION:{schedule_node['node_id']}",
                ),
                "source_node_id": node["node_id"],
                "target_node_id": schedule_node["node_id"],
                "relation": "VERIFIES_EVENT_VERSION",
                "basis": "EXACT_EVENT_VERSION_ID",
            })

    consensus_observations = context.get("consensus_observations", [])
    if not isinstance(consensus_observations, list):
        raise ValueError("macro consensus_observations must be a list")
    consensus_ids: set[str] = set()
    consensus_nodes = 0
    eligible_consensus_nodes = 0
    for record in consensus_observations:
        if not isinstance(record, dict):
            raise ValueError("macro consensus observations must be objects")
        if record.get("schema_version") != "macro-consensus-observation/0.1.0":
            raise ValueError("macro consensus observation schema is unsupported")
        identity = record.get("consensus_observation_id")
        event_id = record.get("event_id")
        event_version_id = record.get("event_version_id")
        provider_id = record.get("provider_id")
        if not all(isinstance(value, str) and value for value in (
            identity, event_id, event_version_id, provider_id,
        )):
            raise ValueError("macro consensus observation identity is incomplete")
        if identity in consensus_ids:
            raise ValueError("duplicate macro consensus observation identity")
        consensus_ids.add(identity)
        first_seen_at = _timestamp(record.get("first_seen_at"), "consensus first_seen_at")
        available_at = _timestamp(record.get("available_at"), "consensus available_at")
        if first_seen_at != available_at:
            raise ValueError("consensus available_at must equal first_seen_at")
        if available_at > as_of or record.get("cutoff_verified") is not True:
            raise ValueError("consensus observation is not verified available at the graph cutoff")
        if record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
            raise ValueError("consensus availability basis is invalid")
        try:
            value = Decimal(str(record.get("value")))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("consensus observation value is invalid") from exc
        if not value.is_finite():
            raise ValueError("consensus observation value must be finite")
        for field in (
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "release_stage",
            "source_family_id", "source_edition_id", "aggregation_method",
            "source_reference", "forecast_type", "source_payload_sha256",
        ):
            if not isinstance(record.get(field), str) or not record[field]:
                raise ValueError(f"consensus observation {field} is required")
        link_status = record.get("event_version_link_status")
        if link_status not in {
            "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED", "UNLINKED",
        }:
            raise ValueError("consensus event-version linkage status is invalid")
        point_status = record.get("point_in_time_status")
        if point_status not in {
            "PRE_RELEASE_VERIFIED", "PRE_RELEASE_TIME_ONLY",
            "AFTER_SCHEDULED_RELEASE", "SCHEDULE_UNKNOWN",
            "HISTORICAL_AVAILABILITY_UNVERIFIED",
        }:
            raise ValueError("consensus point-in-time status is invalid")
        historical_basis = record.get("historical_availability_basis")
        if historical_basis not in {
            "CURRENT_SYSTEM_CAPTURE", "HISTORICAL_AVAILABILITY_UNVERIFIED",
        }:
            raise ValueError("consensus historical availability basis is invalid")
        if record.get("forecast_type") not in {
            "SURVEY_CONSENSUS", "PROVIDER_CONSENSUS", "MODEL_ESTIMATE",
        }:
            raise ValueError("consensus forecast_type is invalid")
        source_family_count = record.get("source_family_count")
        if source_family_count is not None and (
            isinstance(source_family_count, bool)
            or not isinstance(source_family_count, int)
            or source_family_count < 1
        ):
            raise ValueError("consensus source_family_count is invalid")
        scheduled_raw = record.get("scheduled_at")
        if historical_basis == "HISTORICAL_AVAILABILITY_UNVERIFIED":
            expected_point_status = "HISTORICAL_AVAILABILITY_UNVERIFIED"
        elif scheduled_raw is None:
            expected_point_status = "SCHEDULE_UNKNOWN"
        else:
            scheduled_cutoff = _timestamp(scheduled_raw, "consensus scheduled_at")
            if available_at >= scheduled_cutoff:
                expected_point_status = "AFTER_SCHEDULED_RELEASE"
            elif link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION":
                expected_point_status = "PRE_RELEASE_VERIFIED"
            else:
                expected_point_status = "PRE_RELEASE_TIME_ONLY"
        if point_status != expected_point_status:
            raise ValueError("consensus point-in-time status does not match its timestamps and provenance")
        eligible = point_status == "PRE_RELEASE_VERIFIED"
        if record.get("point_in_time_eligible") is not eligible:
            raise ValueError("consensus point-in-time eligibility conflicts with its status")
        if eligible and link_status != "VERIFIED_LOCAL_SCHEDULE_VERSION":
            raise ValueError("eligible pre-release consensus requires verified event-version linkage")
        source_hash = record.get("source_payload_sha256")
        if not isinstance(source_hash, str) or len(source_hash) != 64 or any(
            character not in "0123456789abcdef" for character in source_hash
        ):
            raise ValueError("consensus source payload hash is invalid")
        provider_updated_at = record.get("provider_updated_at")
        if provider_updated_at is not None and _timestamp(
            provider_updated_at, "consensus provider_updated_at"
        ) > first_seen_at:
            raise ValueError("consensus provider_updated_at is later than first_seen_at")
        schedule_node = schedule_nodes_by_version.get(event_version_id)
        if link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION":
            if schedule_node is None:
                raise ValueError("verified consensus event version is missing from the point-in-time calendar graph")
            if (
                schedule_node["payload"]["event_id"] != event_id
                or schedule_node["payload"]["source_id"] != record.get("event_version_source_id")
            ):
                raise ValueError("verified consensus event version conflicts with calendar graph identity")
            if _timestamp(schedule_node["available_at"], "consensus schedule version available_at") > available_at:
                raise ValueError("consensus references a calendar version not yet available at first_seen_at")
        event_time = record.get("scheduled_at") or first_seen_at.isoformat()
        event_time = _timestamp(event_time, "consensus event_time")
        node = {
            "node_id": _node_id("consensus_observation", identity),
            "node_type": "MACRO_CONSENSUS_OBSERVATION",
            "source_collection": "macro_consensus_observations",
            "source_identity": identity,
            "instrument": "US_MACRO",
            "timeframe": "EVENT",
            "event_time": event_time.isoformat(),
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": provider_id,
            "detector_version": record["schema_version"],
            "payload": {
                "consensus_observation_id": identity,
                "event_id": event_id,
                "event_version_id": event_version_id,
                "metric_id": record["metric_id"],
                "measure_definition": record["measure_definition"],
                "value": format(value, "f"),
                "unit": record["unit"],
                "reference_period": record["reference_period"],
                "seasonal_adjustment": record["seasonal_adjustment"],
                "rate_basis": record["rate_basis"],
                "release_stage": record["release_stage"],
                "forecast_type": record["forecast_type"],
                "provider_id": provider_id,
                "source_family_id": record["source_family_id"],
                "source_edition_id": record["source_edition_id"],
                "source_reference": record["source_reference"],
                "aggregation_method": record["aggregation_method"],
                "source_family_count": record.get("source_family_count"),
                "provider_updated_at": record.get("provider_updated_at"),
                "first_seen_at": first_seen_at.isoformat(),
                "available_at": available_at.isoformat(),
                "event_version_link_status": link_status,
                "point_in_time_status": point_status,
                "point_in_time_eligible": eligible,
                "source_payload_sha256": record["source_payload_sha256"],
                "source_payload_hash_basis": record.get("source_payload_hash_basis"),
            },
        }
        nodes.append(node)
        consensus_nodes += 1
        if eligible:
            eligible_consensus_nodes += 1
        if schedule_node is not None and link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION":
            edges.append({
                "edge_id": _node_id(
                    "edge",
                    f"{node['node_id']}:EXPECTATION_FOR_EVENT_VERSION:{schedule_node['node_id']}",
                ),
                "source_node_id": node["node_id"],
                "target_node_id": schedule_node["node_id"],
                "relation": "EXPECTATION_FOR_EVENT_VERSION",
                "basis": "EXACT_EVENT_VERSION_ID",
            })


    release_nodes_by_id = {
        node["payload"]["verification_id"]: node
        for node in nodes
        if node["node_type"] == "MACRO_RELEASE_VERIFICATION"
    }

    supplementary_records = context.get("supplementary_release_evidence", [])
    if not isinstance(supplementary_records, list):
        raise ValueError("macro supplementary_release_evidence must be a list")
    supplementary_ids: set[str] = set()
    supplementary_nodes = 0
    for record in supplementary_records:
        if not isinstance(record, dict):
            raise ValueError("macro supplementary release evidence records must be objects")
        if record.get("schema_version") != "macro-supplementary-release-evidence/0.1.0":
            raise ValueError("macro supplementary release evidence schema is unsupported")
        identity = record.get("supplementary_evidence_id")
        parent_id = record.get("parent_release_verification_id")
        event_id = record.get("event_id")
        event_version_id = record.get("event_version_id")
        if not all(isinstance(value, str) and value for value in (
            identity, parent_id, event_id, event_version_id,
        )):
            raise ValueError("macro supplementary release evidence identity is incomplete")
        if identity in supplementary_ids:
            raise ValueError("duplicate macro supplementary release evidence identity")
        supplementary_ids.add(identity)
        parent = release_nodes_by_id.get(parent_id)
        if parent is None:
            raise ValueError("supplementary evidence requires its public verified parent release node")
        parent_payload = parent["payload"]
        if (
            parent_payload["event_id"] != event_id
            or parent_payload["event_version_id"] != event_version_id
            or parent_payload["publisher"] != record.get("publisher")
            or parent["source"] != record.get("publisher_source_id")
            or parent_payload["reference_period"] != record.get("parent_reference_period")
            or parent_payload["source_url"] == record.get("source_url")
        ):
            raise ValueError("supplementary evidence conflicts with its parent release graph identity")
        if record.get("source_review_status") != "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT":
            raise ValueError("supplementary evidence must carry explicit human source review")
        if record.get("linkage_basis") != "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID":
            raise ValueError("supplementary evidence linkage basis is invalid")
        if record.get("evidence_role") not in {
            "SUPPLEMENTARY_RELEASE_TABLE", "SUPPLEMENTARY_RELEASE_DOCUMENT",
        }:
            raise ValueError("supplementary evidence role is unsupported")
        for field in (
            "source_url", "expected_page_title", "expected_reference_period_label",
            "expected_page_marker",
        ):
            if not isinstance(record.get(field), str) or not record[field]:
                raise ValueError(f"supplementary evidence {field} is required")
        evidence_hash = record.get("evidence_sha256")
        if not isinstance(evidence_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", evidence_hash):
            raise ValueError("supplementary evidence SHA-256 is invalid")
        evidence_bytes = record.get("evidence_bytes")
        if isinstance(evidence_bytes, bool) or not isinstance(evidence_bytes, int) or evidence_bytes < 1:
            raise ValueError("supplementary evidence byte count is invalid")
        first_seen_at = _timestamp(record.get("first_seen_at"), "supplementary first_seen_at")
        available_at = _timestamp(record.get("available_at"), "supplementary available_at")
        if (
            first_seen_at != available_at
            or available_at > as_of
            or record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM"
        ):
            raise ValueError("supplementary evidence availability is invalid at the graph cutoff")
        if available_at < _timestamp(parent["available_at"], "parent release available_at"):
            raise ValueError("supplementary evidence cannot predate its parent release observation")
        source_url = record["source_url"]
        if not source_url.startswith("https://"):
            raise ValueError("supplementary evidence source URL must be HTTPS")
        node = {
            "node_id": _node_id("macro_supplementary_release_evidence", identity),
            "node_type": "MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE",
            "source_collection": "macro_supplementary_release_evidence",
            "source_identity": identity,
            "instrument": "US_MACRO",
            "timeframe": "EVENT",
            "event_time": parent["event_time"],
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": record["publisher_source_id"],
            "detector_version": record["schema_version"],
            "payload": {
                "supplementary_evidence_id": identity,
                "parent_release_verification_id": parent_id,
                "event_id": event_id,
                "event_version_id": event_version_id,
                "publisher": record["publisher"],
                "publisher_source_id": record["publisher_source_id"],
                "source_url": source_url,
                "evidence_role": record["evidence_role"],
                "expected_page_title": record["expected_page_title"],
                "expected_reference_period_label": record["expected_reference_period_label"],
                "expected_page_marker": record["expected_page_marker"],
                "source_review_status": record["source_review_status"],
                "linkage_basis": record["linkage_basis"],
                "first_seen_at": first_seen_at.isoformat(),
                "available_at": available_at.isoformat(),
                "availability_basis": record["availability_basis"],
                "evidence_sha256": evidence_hash,
                "evidence_bytes": evidence_bytes,
            },
        }
        nodes.append(node)
        supplementary_nodes += 1
        edges.append({
            "edge_id": _node_id(
                "edge",
                f"{node['node_id']}:SUPPLEMENTARY_EVIDENCE_FOR_RELEASE:{parent['node_id']}",
            ),
            "source_node_id": node["node_id"],
            "target_node_id": parent["node_id"],
            "relation": "SUPPLEMENTARY_EVIDENCE_FOR_RELEASE",
            "basis": "EXACT_PARENT_RELEASE_VERIFICATION_AND_EVENT_VERSION_IDS",
        })

    supplementary_nodes_by_id = {
        node["payload"]["supplementary_evidence_id"]: node
        for node in nodes
        if node["node_type"] == "MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE"
    }

    actual_observations = context.get("actual_observations", [])
    if not isinstance(actual_observations, list):
        raise ValueError("macro actual_observations must be a list")
    actual_ids: set[str] = set()
    actual_stage_keys: set[tuple] = set()
    actual_nodes_by_id: dict[str, dict[str, Any]] = {}
    actual_nodes = 0
    actual_initial_prints = 0
    actual_revisions = 0
    actual_supplementary_extractions = 0
    for record in actual_observations:
        if not isinstance(record, dict):
            raise ValueError("macro actual observations must be objects")
        if record.get("schema_version") not in {
            "macro-actual-observation/0.1.0", "macro-actual-observation/0.2.0",
        }:
            raise ValueError("macro actual observation schema is unsupported")
        if (
            record.get("supplementary_evidence_id") is not None
            and record.get("schema_version") != "macro-actual-observation/0.2.0"
        ):
            raise ValueError("supplementary actual provenance requires schema 0.2.0")
        identity = record.get("actual_observation_id")
        if not isinstance(identity, str) or not identity or identity in actual_ids:
            raise ValueError("macro actual observation identity is missing or duplicated")
        actual_ids.add(identity)
        for field in (
            "event_id", "event_version_id", "release_verification_id",
            "metric_id", "measure_definition", "unit", "reference_period",
            "publisher_release_reference_period", "seasonal_adjustment",
            "rate_basis", "publisher", "publisher_source_id",
            "source_reference", "source_evidence_sha256", "extraction_method",
            "extractor_version",
        ):
            if not isinstance(record.get(field), str) or not record[field]:
                raise ValueError(f"macro actual observation {field} is required")
        if record.get("epistemic_class") != "OBSERVATION":
            raise ValueError("macro actual values must have OBSERVATION epistemic class")
        extraction_method = record.get("extraction_method")
        if extraction_method not in {
            "MANUAL_VERIFIED_TRANSCRIPTION", "PUBLISHER_HTML_TABLE_EXACT_CELL",
        }:
            raise ValueError("macro actual extraction method is unsupported")
        if extraction_method == "PUBLISHER_HTML_TABLE_EXACT_CELL":
            for field in (
                "table_id", "table_fingerprint", "row_label", "column_header",
                "raw_cell_text", "extractor_version",
            ):
                if not isinstance(record.get(field), str) or not record[field]:
                    raise ValueError(f"macro actual exact-cell extraction {field} is required")
            if (
                not isinstance(record["table_id"], str)
                or not re.fullmatch(r"tbl_[0-9]{3,6}_[a-f0-9]{16}", record["table_id"])
            ):
                raise ValueError("macro actual table_id is invalid")
            if len(record["table_fingerprint"]) != 64 or any(
                character not in "0123456789abcdef" for character in record["table_fingerprint"]
            ):
                raise ValueError("macro actual table fingerprint is invalid")
            parsed_cell_value, parsed_prefix, parsed_suffix = parse_numeric_cell_text(
                record["raw_cell_text"]
            )
            if (
                parsed_cell_value != record.get("value")
                or parsed_prefix != record.get("numeric_prefix")
                or parsed_suffix != record.get("numeric_suffix")
            ):
                raise ValueError("macro actual value does not match its exact publisher table cell")
            for field in ("table_ordinal", "row_index", "column_index", "header_row_index"):
                number = record.get(field)
                if isinstance(number, bool) or not isinstance(number, int) or number < 0:
                    raise ValueError(f"macro actual exact-cell extraction {field} is invalid")
            if record["table_ordinal"] < 1:
                raise ValueError("macro actual table_ordinal must be positive")
            expected_table_id = f"tbl_{record['table_ordinal']:03d}_{record['table_fingerprint'][:16]}"
            if record["table_id"] != expected_table_id:
                raise ValueError("macro actual table_id does not match its ordinal and fingerprint")
            if record.get("numeric_prefix") not in {"", "$"} or record.get("numeric_suffix") not in {"", "%"}:
                raise ValueError("macro actual numeric affixes are unsupported")
        if record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
            raise ValueError("macro actual availability basis is invalid")
        first_seen_at = _timestamp(record.get("first_seen_at"), "actual first_seen_at")
        available_at = _timestamp(record.get("available_at"), "actual available_at")
        if first_seen_at != available_at or available_at > as_of:
            raise ValueError("macro actual availability must equal first_seen_at and be <= as_of")
        if record.get("cutoff_verified") is not True:
            raise ValueError("macro actual observation is not verified available at the graph cutoff")
        if not isinstance(record.get("value"), str):
            raise ValueError("macro actual value must be a decimal string")
        try:
            actual_value = Decimal(record["value"])
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("macro actual value is invalid") from exc
        if not actual_value.is_finite():
            raise ValueError("macro actual value must be finite")
        release_node = release_nodes_by_id.get(record["release_verification_id"])
        if release_node is None:
            raise ValueError("macro actual observation requires a verified publisher release node")
        release_payload = release_node["payload"]
        if release_payload["event_version_link_status"] not in {
            "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED",
        }:
            raise ValueError("macro actual requires an explicit, non-unlinked release event version")
        if (
            release_payload["event_id"] != record["event_id"]
            or release_payload["event_version_id"] != record["event_version_id"]
            or release_payload["publisher"] != record["publisher"]
            or release_node["source"] != record["publisher_source_id"]
            or release_payload["reference_period"] != record["publisher_release_reference_period"]
        ):
            raise ValueError("macro actual observation provenance conflicts with its verified release")

        supplementary_evidence_id = record.get("supplementary_evidence_id")
        supplementary_node = None
        if supplementary_evidence_id is None:
            if (
                release_payload["evidence_sha256"] != record["source_evidence_sha256"]
                or release_payload["source_url"] != record["source_reference"]
            ):
                raise ValueError("macro actual observation provenance conflicts with its verified release")
        else:
            supplementary_node = supplementary_nodes_by_id.get(supplementary_evidence_id)
            if supplementary_node is None:
                raise ValueError("macro actual supplementary evidence node is missing at the graph cutoff")
            supplementary_payload = supplementary_node["payload"]
            if (
                supplementary_payload["parent_release_verification_id"] != record["release_verification_id"]
                or supplementary_payload["event_id"] != record["event_id"]
                or supplementary_payload["event_version_id"] != record["event_version_id"]
                or supplementary_payload["publisher"] != record["publisher"]
                or supplementary_payload["publisher_source_id"] != record["publisher_source_id"]
                or supplementary_payload["evidence_sha256"] != record["source_evidence_sha256"]
                or supplementary_payload["source_url"] != record["source_reference"]
            ):
                raise ValueError("macro actual observation provenance conflicts with its supplementary evidence")
            if available_at < _timestamp(
                supplementary_node["available_at"], "supplementary evidence available_at"
            ):
                raise ValueError("macro actual observation cannot predate its supplementary evidence")
        if available_at < _timestamp(release_node["available_at"], "verified release available_at"):
            raise ValueError("macro actual observation cannot predate its verified release")
        stage = record.get("release_stage")
        revision_number = record.get("revision_number")
        if stage == "INITIAL":
            expected_revision_number = 0
            if record.get("supersedes_actual_observation_id") is not None:
                raise ValueError("INITIAL macro actual cannot supersede another observation")
            actual_initial_prints += 1
        elif isinstance(stage, str) and stage.startswith("REVISION_"):
            try:
                expected_revision_number = int(stage.removeprefix("REVISION_"))
            except ValueError as exc:
                raise ValueError("macro actual revision stage is invalid") from exc
            if expected_revision_number < 1:
                raise ValueError("macro actual revision stage is invalid")
            if record.get("supersedes_actual_observation_id") is None:
                raise ValueError("macro actual revision requires a predecessor")
            actual_revisions += 1
        else:
            raise ValueError("macro actual release_stage is unsupported")
        if (
            isinstance(revision_number, bool)
            or not isinstance(revision_number, int)
            or revision_number != expected_revision_number
        ):
            raise ValueError("macro actual revision_number conflicts with release_stage")
        stage_key = (
            record["publisher"], record["metric_id"], record["reference_period"],
            record["seasonal_adjustment"], record["rate_basis"], stage,
        )
        if stage_key in actual_stage_keys:
            raise ValueError("duplicate macro actual release stage")
        actual_stage_keys.add(stage_key)
        node = {
            "node_id": _node_id("macro_actual_observation", identity),
            "node_type": "MACRO_ACTUAL_OBSERVATION",
            "source_collection": "macro_actual_observations",
            "source_identity": identity,
            "instrument": "US_MACRO",
            "timeframe": "EVENT",
            "event_time": release_payload.get("publisher_declared_release_at")
                or release_payload.get("event_time")
                or first_seen_at.isoformat(),
            "available_at": available_at.isoformat(),
            "epistemic_class": "OBSERVATION",
            "source": record["publisher_source_id"],
            "detector_version": record["schema_version"],
            "payload": {
                "actual_observation_id": identity,
                "event_id": record["event_id"],
                "event_version_id": record["event_version_id"],
                "release_verification_id": record["release_verification_id"],
                "supplementary_evidence_id": supplementary_evidence_id,
                "metric_id": record["metric_id"],
                "measure_definition": record["measure_definition"],
                "value": format(actual_value, "f"),
                "unit": record["unit"],
                "reference_period": record["reference_period"],
                "seasonal_adjustment": record["seasonal_adjustment"],
                "rate_basis": record["rate_basis"],
                "release_stage": stage,
                "publisher_release_reference_period": record["publisher_release_reference_period"],
                "revision_number": revision_number,
                "supersedes_actual_observation_id": record.get("supersedes_actual_observation_id"),
                "publisher": record["publisher"],
                "publisher_source_id": record["publisher_source_id"],
                "source_reference": record["source_reference"],
                "source_evidence_sha256": record["source_evidence_sha256"],
                "first_seen_at": first_seen_at.isoformat(),
                "available_at": available_at.isoformat(),
                "availability_basis": record["availability_basis"],
                "extraction_method": extraction_method,
                "extractor_version": record["extractor_version"],
                "table_extraction": ({
                    "table_id": record["table_id"],
                    "table_fingerprint": record["table_fingerprint"],
                    "table_ordinal": record["table_ordinal"],
                    "table_caption": record.get("table_caption", ""),
                    "row_index": record["row_index"],
                    "column_index": record["column_index"],
                    "header_row_index": record["header_row_index"],
                    "row_label": record["row_label"],
                    "column_header": record["column_header"],
                    "raw_cell_text": record["raw_cell_text"],
                    "numeric_prefix": record["numeric_prefix"],
                    "numeric_suffix": record["numeric_suffix"],
                } if extraction_method == "PUBLISHER_HTML_TABLE_EXACT_CELL" else None),
            },
        }
        actual_nodes_by_id[identity] = node
        nodes.append(node)
        edges.append({
            "edge_id": _node_id(
                "edge",
                f"{node['node_id']}:EXTRACTED_FROM_VERIFIED_RELEASE:{release_node['node_id']}",
            ),
            "source_node_id": node["node_id"],
            "target_node_id": release_node["node_id"],
            "relation": "EXTRACTED_FROM_VERIFIED_RELEASE",
            "basis": (
                "PARENT_RELEASE_OF_SUPPLEMENTARY_EVIDENCE"
                if supplementary_node is not None
                else "EXACT_RELEASE_VERIFICATION_ID_AND_RAW_EVIDENCE_HASH"
            ),
        })
        if supplementary_node is not None:
            actual_supplementary_extractions += 1
            edges.append({
                "edge_id": _node_id(
                    "edge",
                    f"{node['node_id']}:EXTRACTED_FROM_SUPPLEMENTARY_RELEASE_EVIDENCE:{supplementary_node['node_id']}",
                ),
                "source_node_id": node["node_id"],
                "target_node_id": supplementary_node["node_id"],
                "relation": "EXTRACTED_FROM_SUPPLEMENTARY_RELEASE_EVIDENCE",
                "basis": "EXACT_SUPPLEMENTARY_EVIDENCE_ID_AND_RAW_EVIDENCE_HASH",
            })
        actual_nodes += 1

    for record in actual_observations:
        if record["revision_number"] == 0:
            continue
        predecessor_id = record["supersedes_actual_observation_id"]
        predecessor = actual_nodes_by_id.get(predecessor_id)
        if predecessor is None:
            raise ValueError("macro actual revision predecessor is missing at the graph cutoff")
        previous = predecessor["payload"]
        current = record
        if previous["revision_number"] != record["revision_number"] - 1:
            raise ValueError("macro actual revision must supersede the immediately preceding revision")
        dimensions = (
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "publisher", "publisher_source_id",
        )
        if any(previous[field] != current[field] for field in dimensions):
            raise ValueError("macro actual revision changes the metric identity or semantics")
        if _timestamp(predecessor["available_at"], "actual predecessor available_at") >= _timestamp(
            current["available_at"], "actual revision available_at"
        ):
            raise ValueError("macro actual revision must become available after its predecessor")
        current_node = actual_nodes_by_id[record["actual_observation_id"]]
        edges.append({
            "edge_id": _node_id(
                "edge",
                f"{current_node['node_id']}:REVISES:{predecessor['node_id']}",
            ),
            "source_node_id": current_node["node_id"],
            "target_node_id": predecessor["node_id"],
            "relation": "REVISES",
            "basis": "EXPLICIT_IMMUTABLE_PREDECESSOR_ID",
        })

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
            dependency_date = date.fromisoformat(dependency["event_time"])
            if dependency_date > observation_date:
                raise ValueError("macro feature dependency observation date is in the future")
            if _timestamp(dependency["available_at"], "dependency available_at") > available_at:
                raise ValueError("macro feature available_at precedes a dependency")
            dependency_nodes.append(dependency)
        if max(date.fromisoformat(item["event_time"]) for item in dependency_nodes) != observation_date:
            raise ValueError("macro feature dependencies do not include its observation date")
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
            "macro_release_calendar_versions": {
                "eligible_rows": len(schedule_nodes_by_version),
                "included_nodes": len(schedule_nodes_by_version),
            },
            "macro_release_verifications": {
                "eligible_rows": len(release_verification_ids),
                "included_nodes": release_verification_nodes,
                "not_public_eligible_rows": non_public_release_verifications,
            },
            "macro_supplementary_release_evidence": {
                "eligible_rows": len(supplementary_ids),
                "included_nodes": supplementary_nodes,
                "human_review_required": True,
            },
            "macro_consensus_observations": {
                "eligible_rows": len(consensus_ids),
                "included_nodes": consensus_nodes,
                "pre_release_verified_nodes": eligible_consensus_nodes,
            },
            "macro_actual_observations": {
                "eligible_rows": len(actual_ids),
                "included_nodes": actual_nodes,
                "initial_prints": actual_initial_prints,
                "revisions": actual_revisions,
                "supplementary_page_extractions": actual_supplementary_extractions,
            },
        },
        "nodes": nodes,
        "edges": edges,
        "relationship_policy": {
            "directional_interpretation": "NOT_INFERRED",
            "causality": "NOT_INFERRED",
            "feature_dependencies": "EXPLICIT_ONLY",
            "release_publication": "VERIFIED_PUBLISHER_PAGE_AND_FIRST_SEEN_AFTER_RELEASE",
            "supplementary_release_evidence": "MANUALLY_REVIEWED_OFFICIAL_PAGE_LINKED_TO_EXACT_PARENT_RELEASE; NOT_A_SEPARATE_RELEASE_VERIFICATION",
            "consensus": "POINT_IN_TIME_OBSERVATION_ONLY; NO_DIRECTIONAL_INTERPRETATION",
            "actuals": "MANUALLY_REVIEWED_TRANSCRIPTION_OR_EXACT_FINGERPRINTED_PUBLISHER_TABLE_CELL_WITH_PRIMARY_OR_SUPPLEMENTARY_PROVENANCE; NO_FUZZY_MATCHING",
        },
    }
