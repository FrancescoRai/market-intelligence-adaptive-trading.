"""Command-line entry point for the local application."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
import math
import sys
from pathlib import Path

from .settings import settings
from .storage import SQLiteStore


def _cursor_advance_allowed(fetch_meta: dict) -> bool:
    """Fail closed when the adapter warns that incremental history may be truncated."""
    return not bool(fetch_meta.get("cursor_lag_may_be_truncated", False))


def _strict_json_object_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError("duplicate JSON key: "+str(key))
        result[key]=value
    return result


def _load_portfolio_risk_review_inputs(input_path):
    if not input_path:return None
    path=Path(input_path).expanduser().resolve()
    payload=json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=_strict_json_object_pairs,
        parse_constant=lambda value:(_ for _ in ()).throw(ValueError("nonfinite JSON value: "+value)))
    if not isinstance(payload,dict):raise ValueError("portfolio risk input must be a JSON object")
    contract=payload.get("portfolio_contract_inputs")
    if isinstance(contract,dict):
        for key in ("order_intent_store_path","paper_execution_journal_path"):
            value=contract.get(key)
            if isinstance(value,str) and value.strip() and not Path(value).expanduser().is_absolute():
                contract[key]=str((path.parent/Path(value)).resolve())
    return payload


def _sync_failure_metadata(frame, output_paths: list, phase: str, exc: Exception) -> tuple:
    """Preserve the furthest confirmed sync phase and all data observed before failure."""
    received_bars = len(frame) if frame is not None else 0
    first_timestamp = last_timestamp = None
    if received_bars:
        first_timestamp = frame["time"].iloc[0].isoformat()
        last_timestamp = frame["time"].iloc[-1].isoformat()
    output_path = ";".join(Path(path).as_posix() for path in output_paths) or None
    error = f"phase={phase}; {type(exc).__name__}: {exc}"
    return received_bars, first_timestamp, last_timestamp, output_path, error


def _load_scenario_definitions(config_path: str | None) -> list[dict]:
    if not config_path:
        return []
    config_file = Path(config_path)
    if not config_file.exists():
        raise ValueError(f"Scenario config not found: {config_file}")
    payload = json.loads(config_file.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Scenario config must contain a JSON object")
    if payload.get("schema_version") not in {
        "scenario-config/0.1.0", "scenario-config/0.2.0",
    }:
        raise ValueError("Unsupported scenario config schema_version")
    scenarios = payload.get("scenarios", [])
    if not isinstance(scenarios, list):
        raise ValueError("Scenario config scenarios must be a list")
    return scenarios



def _load_methodology_runtime_rules(config_path: str | None):
    """Load only explicit, source-backed methodology rules from reviewed JSON."""
    if not config_path:
        return []
    from .methodology import MethodologyRule
    from .methodology_runtime import MethodologyPredicate, MethodologyRuntimeRule

    config_file = Path(config_path)
    if not config_file.exists():
        raise ValueError(f"Methodology config not found: {config_file}")
    payload = json.loads(config_file.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Methodology config must contain a JSON object")
    if payload.get("schema_version") != "methodology-runtime-config/0.1.0":
        raise ValueError("Unsupported methodology config schema_version")
    definitions = payload.get("rules", [])
    if not isinstance(definitions, list):
        raise ValueError("Methodology config rules must be a list")

    loaded = []
    for item in definitions:
        if not isinstance(item, dict):
            raise ValueError("Every methodology rule must be an object")
        rule_data = item.get("rule")
        predicates_data = item.get("predicates")
        if not isinstance(rule_data, dict) or not isinstance(predicates_data, list):
            raise ValueError("Each methodology entry requires rule object and predicates list")
        tuple_fields = (
            "prerequisites", "conditions", "invalidation_conditions",
            "evidence_ids", "counter_evidence_ids", "instruments_validated",
        )
        for field in ("supported_timeframes", "supported_instruments"):
            value = item.get(field, [])
            if not isinstance(value, list):
                raise ValueError(f"Methodology rule {field} must be a list")
        normalized = dict(rule_data)
        for field in tuple_fields:
            value = normalized.get(field, [])
            if not isinstance(value, list):
                raise ValueError(f"Methodology rule {field} must be a list")
            normalized[field] = tuple(value)
        try:
            rule = MethodologyRule(**normalized)
            predicates = tuple(MethodologyPredicate(**predicate) for predicate in predicates_data)
            runtime_rule = MethodologyRuntimeRule(
                rule=rule,
                predicates=predicates,
                supported_timeframes=tuple(item.get("supported_timeframes", [])),
                supported_instruments=tuple(item.get("supported_instruments", [])),
                source_variant=item.get("source_variant"),
            )
            runtime_rule.validate()
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid methodology rule {rule_data.get('rule_id', '<unknown>')}: {exc}") from exc
        loaded.append(runtime_rule)
    return loaded


def cmd_analyze_macro(args: argparse.Namespace) -> int:
    """Build point-in-time macro context from verified local Treasury and BLS snapshots."""
    from .bls_data import BLSFeedError, load_bls_snapshots
    from .economic_calendar import ReleaseCalendarError, load_bls_release_snapshots
    from .bea_calendar import load_bea_release_snapshots
    from .bls_features import build_bls_macro_features
    from .macro_features import build_treasury_curve_features
    from .macro_evidence_graph import build_macro_evidence_graph
    from .release_verification import ReleaseVerificationError, load_release_verifications
    from .consensus_ledger import ConsensusLedgerError, load_consensus_observations
    from .macro_actual_ledger import (
        MacroActualLedgerError,
        load_macro_actual_observations,
    )
    from .macro_supplementary_evidence import (
        SupplementaryReleaseEvidenceError,
        load_supplementary_release_evidences,
    )
    from .treasury_rates import TreasuryFeedError, load_treasury_snapshots

    settings.ensure_directories()
    as_of = args.as_of or datetime.now(timezone.utc).isoformat()
    source_root = settings.data_dir / "macro" / "treasury_rates"
    target = settings.data_dir / "macro" / "macro_context.json"
    try:
        records, archive_metadata = load_treasury_snapshots(source_root, as_of=as_of)
        bls_root = settings.data_dir / "macro" / "bls"
        bls_records, bls_archive_metadata = load_bls_snapshots(bls_root, as_of=as_of)
        release_calendar_root = settings.data_dir / "macro" / "release_calendar" / "bls"
        release_events, release_archive_metadata = load_bls_release_snapshots(
            release_calendar_root, as_of=as_of
        )
        bea_calendar_root = settings.data_dir / "macro" / "release_calendar" / "bea"
        bea_release_events, bea_release_archive = load_bea_release_snapshots(
            bea_calendar_root, as_of=as_of
        )
        release_verification_root = settings.data_dir / "macro" / "release_verifications"
        release_verifications = load_release_verifications(
            release_verification_root, as_of=as_of
        )
        supplementary_root = settings.data_dir / "macro" / "supplementary_release_evidence"
        supplementary_release_evidence = load_supplementary_release_evidences(
            supplementary_root,
            verification_root=release_verification_root,
            as_of=as_of,
        )
        consensus_root = settings.data_dir / "macro" / "consensus"
        consensus_observations = load_consensus_observations(
            consensus_root, as_of=as_of
        )
        actual_root = settings.data_dir / "macro" / "actual_observations"
        actual_observations = load_macro_actual_observations(actual_root, as_of=as_of)
        cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
        if cutoff.tzinfo is None or cutoff.utcoffset() is None:
            raise ValueError("Macro as_of cutoff must be timezone-aware")
        cutoff = cutoff.astimezone(timezone.utc)
        current_schedule_events = release_archive_metadata.get(
            "current_schedule_events", []
        )
        upcoming_release_events = sorted(
            (
                event for event in current_schedule_events
                if datetime.fromisoformat(event["scheduled_at"].replace("Z", "+00:00")) >= cutoff
            ),
            key=lambda item: (item["scheduled_at"], item["event_id"]),
        )
        context = build_treasury_curve_features(records, as_of=as_of)
        context["treasury_feature_count"] = context["feature_count"]
        bls_feature_context = build_bls_macro_features(bls_records, as_of=as_of)
        context["features"].extend(bls_feature_context["features"])
        context["feature_count"] = len(context["features"])
        context["bls_feature_count"] = bls_feature_context["feature_count"]
        context["status"] = "AVAILABLE" if context["features"] else "INSUFFICIENT_DATA"
        context["bls_feature_status"] = bls_feature_context["status"]
        context["bls_latest_observation_date"] = max(
            (record["observation_date"] for record in bls_records),
            default=None,
        )
        context["bls_latest_features"] = bls_feature_context["latest_features"]
        context["bls_missing_inputs_by_date"] = bls_feature_context["missing_inputs_by_date"]
        context["source_observations"].extend(bls_records)
        context["source_observation_count"] = len(context["source_observations"])
        context["release_verifications"] = release_verifications
        context["supplementary_release_evidence"] = supplementary_release_evidence
        context["release_calendar_events"] = sorted(
            [*release_events, *bea_release_events],
            key=lambda item: (item["scheduled_at"], item["event_id"], item["available_at"]),
        )
        context["bea_release_calendar_events"] = bea_release_events
        context["consensus_observations"] = consensus_observations
        context["actual_observations"] = actual_observations
        context["actual_observation_archive"] = {
            "record_count": len(actual_observations),
            "initial_print_count": sum(
                1 for item in actual_observations if item.get("release_stage") == "INITIAL"
            ),
            "revision_count": sum(
                1 for item in actual_observations if item.get("release_stage") != "INITIAL"
            ),
        }
        context["consensus_observation_archive"] = {
            "record_count": len(consensus_observations),
            "pre_release_verified_count": sum(
                1 for item in consensus_observations
                if item.get("point_in_time_eligible") is True
                and item.get("cutoff_verified") is True
            ),
            "unverified_or_non_pre_release_count": sum(
                1 for item in consensus_observations
                if item.get("point_in_time_eligible") is not True
            ),
        }
        context["release_verification_archive"] = {
            "record_count": len(release_verifications),
            "verified_published_count": sum(
                1 for item in release_verifications
                if item.get("verification_status") == "VERIFIED_PUBLISHED"
                and item.get("public_data_eligible") is True
            ),
            "non_public_eligible_count": sum(
                1 for item in release_verifications
                if item.get("public_data_eligible") is not True
            ),
        }
        context["evidence_graph"] = build_macro_evidence_graph(context)
        context["source_archive"] = archive_metadata
        context["bls_source_archive"] = bls_archive_metadata
        context["release_calendar"] = {
            "schema_version": "bls-release-calendar-context/0.1.0",
            "source_archive": release_archive_metadata,
            "event_version_count": len(release_events),
            "current_schedule_event_count": len(current_schedule_events),
            "upcoming_events": upcoming_release_events,
            "limitations": [
                "Scheduled timestamps are BLS calendar observations, not proof of actual publication.",
                "All supported BLS schedule times are interpreted as America/New_York.",
                "Only CPI and Employment Situation schedule pages are currently supported.",
                "Schedule versions are first-seen snapshots; no actual release timestamp is inferred.",
            ],
        }
        current_bea_events = bea_release_archive.get("current_schedule_events", [])
        context["bea_release_calendar"] = {
            "schema_version": "bea-release-calendar-context/0.1.0",
            "source_archive": bea_release_archive,
            "event_version_count": len(bea_release_events),
            "upcoming_events": sorted(
                (event for event in current_bea_events
                 if datetime.fromisoformat(event["scheduled_at"].replace("Z", "+00:00")) >= cutoff),
                key=lambda item: (item["scheduled_at"], item["event_id"]),
            ),
            "limitations": [
                "Scheduled timestamps are BEA calendar observations, not proof of actual publication.",
                "Times are interpreted as America/New_York; availability is the system's first retrieval.",
                "The current official schedule page may show only a rolling subset of releases.",
                "No actual release timestamp or reference period is inferred from the calendar.",
            ],
        }
        temporary = target.with_suffix(target.suffix + ".tmp")
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(
            json.dumps(context, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(target)
    except (
        BLSFeedError, TreasuryFeedError, ReleaseCalendarError, ReleaseVerificationError,
        ConsensusLedgerError, MacroActualLedgerError, SupplementaryReleaseEvidenceError,
        OSError, ValueError, json.JSONDecodeError,
    ) as exc:
        print(json.dumps({
            "status": "FAILED",
            "as_of": as_of,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": context["status"],
        "as_of": context["as_of"],
        "source_observation_count": context["source_observation_count"],
        "feature_count": context["feature_count"],
        "treasury_feature_count": context["treasury_feature_count"],
        "bls_feature_count": context["bls_feature_count"],
        "bls_feature_status": context["bls_feature_status"],
        "bls_latest_observation_date": context["bls_latest_observation_date"],
        "bls_latest_features": context["bls_latest_features"],
        "latest_observation_date": context["latest_observation_date"],
        "latest_features": context["latest_features"],
        "verified_treasury_snapshots": archive_metadata["snapshot_count"],
        "verified_bls_snapshots": bls_archive_metadata["snapshot_count"],
        "verified_bls_release_calendar_snapshots": context["release_calendar"]["source_archive"]["snapshot_count"],
        "upcoming_bls_release_events": context["release_calendar"]["upcoming_events"],
        "verified_bea_release_calendar_snapshots": context["bea_release_calendar"]["source_archive"]["snapshot_count"],
        "upcoming_bea_release_events": context["bea_release_calendar"]["upcoming_events"],
        "verified_macro_release_pages": context["release_verification_archive"]["verified_published_count"],
        "macro_release_verification_nodes": context["evidence_graph"]["source_coverage"]["macro_release_verifications"]["included_nodes"],
        "consensus_observation_count": context["consensus_observation_archive"]["record_count"],
        "pre_release_consensus_verified_count": context["consensus_observation_archive"]["pre_release_verified_count"],
        "macro_consensus_observation_nodes": context["evidence_graph"]["source_coverage"]["macro_consensus_observations"]["included_nodes"],
        "macro_actual_observation_count": context["actual_observation_archive"]["record_count"],
        "macro_actual_initial_print_count": context["actual_observation_archive"]["initial_print_count"],
        "macro_actual_revision_count": context["actual_observation_archive"]["revision_count"],
        "macro_actual_observation_nodes": context["evidence_graph"]["source_coverage"]["macro_actual_observations"]["included_nodes"],
        "macro_evidence_graph_nodes": context["evidence_graph"]["node_count"],
        "macro_evidence_graph_edges": context["evidence_graph"]["edge_count"],
        "output_file": str(target),
    }, indent=2, ensure_ascii=False))
    return 0




def cmd_verify_macro_release(args: argparse.Namespace) -> int:
    """Verify one official BLS/BEA release page and preserve its first-seen evidence."""
    from .release_verification import (
        ReleaseVerificationError,
        fetch_release_page,
        verify_release_page,
        write_release_verification,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "Review publisher page, event identity, reference period, embargo semantics and source rights before acquisition.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("release verification input must be a JSON object")
        required = (
            "publisher", "event_id", "event_version_id", "event_version_source_id",
            "release_type", "expected_title", "reference_period",
            "reference_period_label", "source_url",
        )
        missing = [field for field in required if not isinstance(payload.get(field), str) or not payload[field].strip()]
        if missing:
            raise ValueError(f"release verification input is missing fields: {', '.join(missing)}")
        publisher = payload["publisher"].upper()
        event_version_id = payload["event_version_id"]
        event_version_source_id = payload["event_version_source_id"]
        event_version_link_status = "EXTERNAL_REFERENCE_UNVERIFIED"
        scheduled_at = payload.get("scheduled_at")
        if publisher == "BLS":
            from .economic_calendar import load_bls_release_snapshots
            schedule_root = settings.data_dir / "macro" / "release_calendar" / "bls"
            event_versions, _ = load_bls_release_snapshots(schedule_root)
            matches = [
                item for item in event_versions
                if item.get("event_version_id") == event_version_id
            ]
            if len(matches) != 1:
                raise ValueError(
                    "BLS event_version_id must resolve to exactly one locally verified schedule version"
                )
            schedule_event = matches[0]
            expected_event_code = {
                "CPI": "BLS_CPI",
                "EMPLOYMENT_SITUATION": "BLS_EMPLOYMENT_SITUATION",
            }.get(payload["release_type"])
            if (
                schedule_event.get("event_id") != payload["event_id"]
                or schedule_event.get("event_code") != expected_event_code
                or schedule_event.get("reference_period") != payload["reference_period"]
                or schedule_event.get("source_id") != event_version_source_id
            ):
                raise ValueError("BLS event version does not match event, release type, period or source")
            if scheduled_at is not None and scheduled_at != schedule_event.get("scheduled_at"):
                raise ValueError("Input scheduled_at conflicts with the selected BLS event version")
            scheduled_at = schedule_event["scheduled_at"]
            event_version_link_status = "VERIFIED_LOCAL_SCHEDULE_VERSION"
        raw_page, final_url = fetch_release_page(
            publisher, payload["source_url"], timeout=args.timeout
        )
        observed_at = datetime.now(timezone.utc)
        record = verify_release_page(
            raw_page,
            publisher=publisher,
            event_id=payload["event_id"],
            release_type=payload["release_type"],
            expected_title=payload["expected_title"],
            reference_period=payload["reference_period"],
            reference_period_label=payload["reference_period_label"],
            source_url=final_url,
            observed_at=observed_at,
            scheduled_at=scheduled_at,
            event_version_id=event_version_id,
            event_version_source_id=event_version_source_id,
            event_version_link_status=event_version_link_status,
        )
        output_dir = settings.data_dir / "macro" / "release_verifications"
        destination = write_release_verification(record, raw_page, output_dir)
    except (RuntimeError, OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": record["verification_status"],
        "public_data_eligible": record["public_data_eligible"],
        "event_id": record["event_id"],
        "event_version_id": record["event_version_id"],
        "event_version_link_status": record["event_version_link_status"],
        "publisher_statement_kind": record["publisher_statement_kind"],
        "publisher": record["publisher"],
        "reference_period": record["reference_period"],
        "publisher_declared_release_at": record["publisher_declared_release_at"],
        "first_seen_at": record["first_seen_at"],
        "available_at": record["available_at"],
        "actual_published_at": record["actual_published_at"],
        "verification_id": record["verification_id"],
        "record_directory": str(destination),
    }, indent=2, ensure_ascii=False))
    return 0 if record["public_data_eligible"] else 2








def cmd_record_macro_supplementary_evidence(args: argparse.Namespace) -> int:
    """Archive a locally captured official supplementary page linked to a verified release."""
    from .release_verification import load_release_verification
    from .macro_supplementary_evidence import (
        SupplementaryReleaseEvidenceError,
        record_supplementary_release_evidence,
        load_supplementary_release_evidence,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "Review the official publisher URL, page identity, reference period and relationship to the parent release before archiving.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("supplementary evidence input must be a JSON object")
        required = (
            "parent_release_verification_id", "source_url", "evidence_role",
            "expected_page_title", "expected_reference_period_label",
            "expected_page_marker", "html_path",
        )
        missing = [
            field for field in required
            if not isinstance(payload.get(field), str) or not payload[field].strip()
        ]
        if missing:
            raise ValueError(
                "supplementary evidence input is missing fields: " + ", ".join(missing)
            )
        reserved = {
            "schema_version", "supplementary_evidence_id", "event_id",
            "event_version_id", "publisher", "publisher_source_id",
            "parent_reference_period", "source_review_status", "linkage_basis",
            "first_seen_at", "available_at", "availability_basis",
            "evidence_sha256", "evidence_bytes",
        }
        supplied_reserved = sorted(reserved.intersection(payload))
        if supplied_reserved:
            raise ValueError(
                "system-derived supplementary evidence fields cannot be supplied: "
                + ", ".join(supplied_reserved)
            )
        parent_id = payload["parent_release_verification_id"]
        if len(parent_id) != 64 or any(
            character not in "0123456789abcdef" for character in parent_id
        ):
            raise ValueError("parent_release_verification_id must be a lowercase SHA-256 identity")
        verification_root = settings.data_dir / "macro" / "release_verifications"
        parent = load_release_verification(verification_root / parent_id)
        html_path = Path(payload["html_path"]).expanduser()
        if html_path.is_symlink() or not html_path.is_file():
            raise ValueError("html_path must identify a regular local HTML file, not a symlink")
        if html_path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError("supplementary HTML file exceeds the 4 MiB evidence limit")
        raw_page = html_path.read_bytes()
        metadata = {
            field: payload[field]
            for field in (
                "source_url", "evidence_role", "expected_page_title",
                "expected_reference_period_label", "expected_page_marker",
            )
        }
        evidence_root = settings.data_dir / "macro" / "supplementary_release_evidence"
        destination = record_supplementary_release_evidence(
            evidence_root,
            parent_verification=parent,
            payload=raw_page,
            metadata=metadata,
        )
        record, _ = load_supplementary_release_evidence(
            destination, parent_verification=parent
        )
    except (
        RuntimeError, OSError, ValueError, KeyError, json.JSONDecodeError,
        SupplementaryReleaseEvidenceError,
    ) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "RECORDED",
        "supplementary_evidence_id": record["supplementary_evidence_id"],
        "parent_release_verification_id": record["parent_release_verification_id"],
        "event_id": record["event_id"],
        "event_version_id": record["event_version_id"],
        "publisher": record["publisher"],
        "source_url": record["source_url"],
        "evidence_role": record["evidence_role"],
        "first_seen_at": record["first_seen_at"],
        "evidence_sha256": record["evidence_sha256"],
        "record_directory": str(destination),
        "network_fetch_performed": False,
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_inspect_macro_release_tables(args: argparse.Namespace) -> int:
    """Inspect exact HTML table structure from a locally verified publisher release."""
    from .release_verification import load_release_verification
    from .macro_release_tables import MacroReleaseTableError, inspect_publisher_tables

    try:
        verification_id = args.verification_id
        if len(verification_id) != 64 or any(
            character not in "0123456789abcdef" for character in verification_id
        ):
            raise ValueError("verification_id must be a lowercase SHA-256 identity")
        verification_root = settings.data_dir / "macro" / "release_verifications"
        verification_dir = verification_root / verification_id
        verification = load_release_verification(verification_dir)
        if (
            verification.get("verification_status") != "VERIFIED_PUBLISHED"
            or verification.get("public_data_eligible") is not True
            or verification.get("schema_version") != "macro-release-verification/0.2.0"
            or verification.get("event_version_link_status") not in {
                "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED",
            }
        ):
            raise ValueError("table inspection requires a public verified release with explicit event-version identity")
        supplementary_evidence_id = getattr(args, "supplementary_evidence_id", None)
        if supplementary_evidence_id:
            from .macro_supplementary_evidence import load_supplementary_release_evidence
            if len(supplementary_evidence_id) != 64 or any(
                character not in "0123456789abcdef" for character in supplementary_evidence_id
            ):
                raise ValueError("supplementary_evidence_id must be a lowercase SHA-256 identity")
            evidence_root = settings.data_dir / "macro" / "supplementary_release_evidence"
            supplementary_record, raw_page = load_supplementary_release_evidence(
                evidence_root / supplementary_evidence_id,
                parent_verification=verification,
            )
        else:
            supplementary_record = None
            raw_page = (verification_dir / "source.html").read_bytes()
        inspection = inspect_publisher_tables(raw_page)
        inspection["tables"] = [
            {key: value for key, value in table.items() if key != "_rows"}
            for table in inspection["tables"]
        ]
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "INSPECTED",
        "verification_id": verification_id,
        "event_id": verification["event_id"],
        "event_version_id": verification["event_version_id"],
        "source_evidence_sha256": (
            supplementary_record["evidence_sha256"]
            if supplementary_record else verification["evidence_sha256"]
        ),
        "supplementary_evidence_id": (
            supplementary_record["supplementary_evidence_id"]
            if supplementary_record else None
        ),
        "inspected_source_url": (
            supplementary_record["source_url"]
            if supplementary_record else verification["source_url"]
        ),
        **inspection,
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_extract_macro_actual(args: argparse.Namespace) -> int:
    """Extract one exact numeric cell from a verified primary or linked supplementary release page."""
    from .release_verification import load_release_verification
    from .macro_release_tables import (
        MacroReleaseTableError,
        extract_exact_numeric_cell,
    )
    from .macro_actual_ledger import (
        MacroActualLedgerError,
        load_macro_actual_observations,
        record_macro_actual_observation,
    )
    from .macro_supplementary_evidence import load_supplementary_release_evidence

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "Review the table fingerprint, exact row/column labels, metric semantics, unit and release stage before extraction.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("macro actual extraction input must be a JSON object")
        required = (
            "release_verification_id", "event_id", "event_version_id",
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "release_stage",
            "table_id", "table_fingerprint", "table_ordinal",
            "row_index", "column_index", "header_row_index",
            "expected_row_label", "expected_column_header", "expected_cell_text",
        )
        missing = [
            field for field in required
            if field not in payload or payload[field] is None
            or (isinstance(payload[field], str) and not payload[field].strip())
        ]
        if missing:
            raise ValueError(
                "macro actual extraction input is missing fields: " + ", ".join(missing)
            )
        reserved = {
            "value", "publisher", "publisher_source_id",
            "publisher_release_reference_period", "source_reference",
            "source_evidence_sha256", "first_seen_at", "available_at",
            "availability_basis", "actual_observation_id", "revision_number",
            "extraction_method", "extractor_version", "epistemic_class",
            "table_caption", "row_label", "column_header", "raw_cell_text",
            "numeric_value", "numeric_prefix", "numeric_suffix", "cutoff_verified",
            "point_in_time_eligible", "actual_published_at",
        }
        supplied_reserved = sorted(reserved.intersection(payload))
        if supplied_reserved:
            raise ValueError(
                "extracted and system-derived fields cannot be supplied: "
                + ", ".join(supplied_reserved)
            )
        verification_id = payload["release_verification_id"]
        if len(verification_id) != 64 or any(
            character not in "0123456789abcdef" for character in verification_id
        ):
            raise ValueError("release_verification_id must be a lowercase SHA-256 identity")
        verification_root = settings.data_dir / "macro" / "release_verifications"
        verification_dir = verification_root / verification_id
        verification = load_release_verification(verification_dir)
        if (
            verification.get("verification_status") != "VERIFIED_PUBLISHED"
            or verification.get("public_data_eligible") is not True
            or verification.get("schema_version") != "macro-release-verification/0.2.0"
            or verification.get("event_version_link_status") not in {
                "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED",
            }
        ):
            raise ValueError("exact-cell extraction requires a public verified release with explicit event-version identity")
        if (
            verification.get("event_id") != payload["event_id"]
            or verification.get("event_version_id") != payload["event_version_id"]
        ):
            raise ValueError("actual event identity does not match the verified publisher release")

        supplementary_evidence_id = payload.get("supplementary_evidence_id")
        if "supplementary_evidence_id" in payload and (
            not isinstance(supplementary_evidence_id, str)
            or not supplementary_evidence_id.strip()
        ):
            raise ValueError("supplementary_evidence_id must be a non-empty SHA-256 identity when supplied")
        if supplementary_evidence_id is not None:
            if len(supplementary_evidence_id) != 64 or any(
                character not in "0123456789abcdef" for character in supplementary_evidence_id
            ):
                raise ValueError("supplementary_evidence_id must be a lowercase SHA-256 identity")
            supplementary_root = settings.data_dir / "macro" / "supplementary_release_evidence"
            supplementary_record, raw_page = load_supplementary_release_evidence(
                supplementary_root / supplementary_evidence_id,
                parent_verification=verification,
            )
            source_reference = supplementary_record["source_url"]
            source_evidence_sha256 = supplementary_record["evidence_sha256"]
        else:
            supplementary_record = None
            raw_page = (verification_dir / "source.html").read_bytes()
            source_reference = verification["source_url"]
            source_evidence_sha256 = verification["evidence_sha256"]

        evidence_available_at = (
            supplementary_record["available_at"]
            if supplementary_record else verification["available_at"]
        )
        if datetime.now(timezone.utc) < datetime.fromisoformat(
            evidence_available_at.replace("Z", "+00:00")
        ):
            raise ValueError("actual extraction cannot predate the selected publisher evidence")

        extraction = extract_exact_numeric_cell(raw_page, {
            field: payload[field]
            for field in (
                "table_id", "table_fingerprint", "table_ordinal",
                "row_index", "column_index", "header_row_index",
                "expected_row_label", "expected_column_header",
            )
        })
        expected_cell_text = payload["expected_cell_text"]
        if not isinstance(expected_cell_text, str) or not expected_cell_text.strip():
            raise ValueError("expected_cell_text must be a non-empty string")
        if expected_cell_text != extraction["raw_cell_text"]:
            raise ValueError("selected publisher cell does not match expected_cell_text")

        record_fields = (
            "release_verification_id", "event_id", "event_version_id",
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "release_stage",
            "supersedes_actual_observation_id", "supplementary_evidence_id",
        )
        record = {
            field: payload[field] for field in record_fields if field in payload
        }
        record.update({
            "value": extraction["numeric_value"],
            "publisher": verification["publisher"],
            "publisher_source_id": verification["publisher_source_id"],
            "publisher_release_reference_period": verification["reference_period"],
            "source_reference": source_reference,
            "source_evidence_sha256": source_evidence_sha256,
            "extraction_method": "PUBLISHER_HTML_TABLE_EXACT_CELL",
            "extractor_version": "macro-release-tables/0.1.0",
            "epistemic_class": "OBSERVATION",
            **{
                key: value for key, value in extraction.items()
                if key != "numeric_value"
            },
        })
        actual_root = settings.data_dir / "macro" / "actual_observations"
        destination = record_macro_actual_observation(actual_root, record)
        stored_records = load_macro_actual_observations(actual_root)
        stored = next(
            (
                item for item in stored_records
                if item["actual_observation_id"] == destination.stem
            ),
            None,
        )
        if stored is None:
            raise MacroActualLedgerError("Persisted macro actual record could not be reloaded")
    except (
        RuntimeError, OSError, ValueError, KeyError, json.JSONDecodeError,
    ) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "EXTRACTED",
        "actual_observation_id": stored["actual_observation_id"],
        "event_id": stored["event_id"],
        "event_version_id": stored["event_version_id"],
        "metric_id": stored["metric_id"],
        "reference_period": stored["reference_period"],
        "publisher_release_reference_period": stored["publisher_release_reference_period"],
        "value": stored["value"],
        "unit": stored["unit"],
        "release_stage": stored["release_stage"],
        "first_seen_at": stored["first_seen_at"],
        "table_id": stored["table_id"],
        "row_label": stored["row_label"],
        "column_header": stored["column_header"],
        "raw_cell_text": stored["raw_cell_text"],
        "source_evidence_sha256": stored["source_evidence_sha256"],
        "source_reference": stored["source_reference"],
        "supplementary_evidence_id": stored.get("supplementary_evidence_id"),
        "record_file": str(destination),
        "extraction_method": stored["extraction_method"],
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_record_macro_actual(args: argparse.Namespace) -> int:
    """Record a reviewed transcription from one already verified publisher release."""
    from .release_verification import (
        ReleaseVerificationError,
        load_release_verification,
    )
    from .macro_actual_ledger import (
        MacroActualLedgerError,
        load_macro_actual_observations,
        record_macro_actual_observation,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "Review the official release evidence and confirm the transcribed metric, value, unit and revision stage.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("macro actual input must be a JSON object")
        required = (
            "release_verification_id", "event_id", "event_version_id",
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "release_stage", "value",
        )
        missing = [
            field for field in required
            if not isinstance(payload.get(field), str) or not payload[field].strip()
        ]
        if missing:
            raise ValueError(f"macro actual input is missing fields: {', '.join(missing)}")
        reserved = {
            "publisher", "publisher_source_id", "publisher_release_reference_period",
            "source_reference", "source_evidence_sha256", "first_seen_at", "available_at",
            "availability_basis", "actual_observation_id", "revision_number",
            "extraction_method", "extractor_version", "epistemic_class",
            "cutoff_verified", "point_in_time_eligible", "actual_published_at",
        }
        supplied_reserved = sorted(reserved.intersection(payload))
        if supplied_reserved:
            raise ValueError(
                "publisher evidence and system-derived fields cannot be supplied: "
                + ", ".join(supplied_reserved)
            )

        verification_root = settings.data_dir / "macro" / "release_verifications"
        verification_id = payload["release_verification_id"]
        if len(verification_id) != 64 or any(
            character not in "0123456789abcdef" for character in verification_id
        ):
            raise ValueError("release_verification_id must be a lowercase SHA-256 identity")
        verification = load_release_verification(verification_root / verification_id)
        if (
            verification.get("verification_status") != "VERIFIED_PUBLISHED"
            or verification.get("public_data_eligible") is not True
        ):
            raise ValueError("actual transcription requires a VERIFIED_PUBLISHED public release record")
        if verification.get("schema_version") != "macro-release-verification/0.2.0":
            raise ValueError("actual transcription requires a release verification with event-version identity")
        if verification.get("event_version_link_status") not in {
            "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED",
        }:
            raise ValueError("actual transcription requires an explicit, non-unlinked event-version reference")
        if (
            verification.get("event_id") != payload["event_id"]
            or verification.get("event_version_id") != payload["event_version_id"]
        ):
            raise ValueError("actual event identity does not match the verified publisher release")
        if verification.get("available_at") is None:
            raise ValueError("verified publisher release has no system availability timestamp")

        if datetime.now(timezone.utc) < datetime.fromisoformat(
            verification["available_at"].replace("Z", "+00:00")
        ):
            raise ValueError("actual transcription cannot predate the verified release observation")
        record = {
            **payload,
            "publisher": verification["publisher"],
            "publisher_source_id": verification["publisher_source_id"],
            "publisher_release_reference_period": verification["reference_period"],
            "source_reference": verification["source_url"],
            "source_evidence_sha256": verification["evidence_sha256"],
            "extraction_method": "MANUAL_VERIFIED_TRANSCRIPTION",
            "extractor_version": "manual-transcription/0.1.0",
            "epistemic_class": "OBSERVATION",
        }
        actual_root = settings.data_dir / "macro" / "actual_observations"
        destination = record_macro_actual_observation(actual_root, record)
        stored_records = load_macro_actual_observations(actual_root)
        record = next(
            (
                item for item in stored_records
                if item["actual_observation_id"] == destination.stem
            ),
            None,
        )
        if record is None:
            raise MacroActualLedgerError("Persisted macro actual record could not be reloaded")
    except (
        RuntimeError, OSError, ValueError, KeyError, json.JSONDecodeError,
    ) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "RECORDED",
        "actual_observation_id": record["actual_observation_id"],
        "event_id": record["event_id"],
        "event_version_id": record["event_version_id"],
        "metric_id": record["metric_id"],
        "value": record["value"],
        "unit": record["unit"],
        "release_stage": record["release_stage"],
        "revision_number": record["revision_number"],
        "first_seen_at": record["first_seen_at"],
        "source_evidence_sha256": record["source_evidence_sha256"],
        "record_file": str(destination),
        "extraction_method": record["extraction_method"],
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_record_consensus_observation(args: argparse.Namespace) -> int:
    """Record one manually supplied consensus snapshot; never fetches a provider."""
    import hashlib
    from .consensus_ledger import (
        ConsensusLedgerError,
        record_consensus_observation,
        validate_consensus_observation,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "reason": "Review provider identity, measure semantics, source rights and input provenance before recording.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    try:
        input_bytes = Path(args.input).read_bytes()
        payload = json.loads(input_bytes.decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("consensus observation input must be a JSON object")
        required = (
            "event_id", "event_version_id", "event_version_source_id",
            "metric_id", "measure_definition", "unit", "reference_period",
            "seasonal_adjustment", "rate_basis", "release_stage", "value",
            "forecast_type", "provider_id", "source_family_id",
            "source_edition_id", "aggregation_method", "source_reference",
        )
        missing = [
            field for field in required
            if not isinstance(payload.get(field), str) or not payload[field].strip()
        ]
        if missing:
            raise ValueError(
                f"consensus observation input is missing fields: {', '.join(missing)}"
            )
        reserved = {
            "first_seen_at", "available_at", "availability_basis",
            "event_version_link_status", "point_in_time_status",
            "point_in_time_eligible", "cutoff_verified",
            "consensus_observation_id", "source_payload_sha256",
            "source_payload_hash_basis",
        }
        supplied_reserved = sorted(reserved.intersection(payload))
        if supplied_reserved:
            raise ValueError(
                "system-derived fields cannot be supplied: " + ", ".join(supplied_reserved)
            )

        event_version_link_status = "EXTERNAL_REFERENCE_UNVERIFIED"
        scheduled_at = payload.get("scheduled_at")
        if payload["event_version_source_id"] == "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A":
            from .economic_calendar import load_bls_release_snapshots
            schedule_root = settings.data_dir / "macro" / "release_calendar" / "bls"
            event_versions, _ = load_bls_release_snapshots(schedule_root)
            matches = [
                item for item in event_versions
                if item.get("event_version_id") == payload["event_version_id"]
            ]
            if len(matches) != 1:
                raise ValueError(
                    "BLS event_version_id must resolve to exactly one local schedule version"
                )
            schedule_event = matches[0]
            if (
                schedule_event.get("event_id") != payload["event_id"]
                or schedule_event.get("reference_period") != payload["reference_period"]
                or schedule_event.get("source_id") != payload["event_version_source_id"]
            ):
                raise ValueError("Consensus event identity does not match the selected BLS schedule version")
            if scheduled_at is not None and scheduled_at != schedule_event.get("scheduled_at"):
                raise ValueError("Consensus scheduled_at conflicts with the selected BLS schedule version")
            scheduled_at = schedule_event["scheduled_at"]
            event_version_link_status = "VERIFIED_LOCAL_SCHEDULE_VERSION"

        first_seen_at = datetime.now(timezone.utc).isoformat()
        normalized_input = json.dumps(
            payload, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
        record = {
            **payload,
            "scheduled_at": scheduled_at,
            "first_seen_at": first_seen_at,
            "available_at": first_seen_at,
            "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
            "event_version_link_status": event_version_link_status,
            "historical_availability_basis": payload.get(
                "historical_availability_basis", "CURRENT_SYSTEM_CAPTURE"
            ),
            "source_payload_sha256": hashlib.sha256(normalized_input).hexdigest(),
            "source_payload_hash_basis": "NORMALIZED_INPUT_FIELDS",
        }
        root = settings.data_dir / "macro" / "consensus"
        record = validate_consensus_observation(record)
        destination = record_consensus_observation(root, record)
    except (RuntimeError, OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "RECORDED",
        "consensus_observation_id": record["consensus_observation_id"],
        "event_id": record["event_id"],
        "event_version_id": record["event_version_id"],
        "event_version_link_status": record["event_version_link_status"],
        "forecast_type": record["forecast_type"],
        "value": record["value"],
        "unit": record["unit"],
        "first_seen_at": record["first_seen_at"],
        "available_at": record["available_at"],
        "point_in_time_status": record["point_in_time_status"],
        "point_in_time_eligible": record["point_in_time_eligible"],
        "record_file": str(destination),
    }, indent=2, ensure_ascii=False))
    return 0

def cmd_sync_bls_release_calendar(args: argparse.Namespace) -> int:
    """Acquire one allowlisted BLS release schedule page and preserve its versions."""
    from .economic_calendar import (
        ReleaseCalendarError,
        fetch_bls_release_schedule,
        parse_bls_release_schedule,
        write_bls_release_snapshot,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "source_id": "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
            "source_registry_status": "DISCOVERED",
            "reason": "Review official schedule pages, Eastern Time semantics, terms and snapshot behavior before acquisition.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    settings.ensure_directories()
    retrieved_at = datetime.now(timezone.utc)
    try:
        payload, source_url = fetch_bls_release_schedule(
            args.release_type, timeout=args.timeout
        )
        events, metadata = parse_bls_release_schedule(
            payload,
            release_type=args.release_type,
            retrieved_at=retrieved_at,
            source_url=source_url,
        )
        output_dir = settings.data_dir / "macro" / "release_calendar" / "bls"
        raw_path, snapshot_path = write_bls_release_snapshot(
            payload, events, metadata, output_dir
        )
    except (ReleaseCalendarError, OSError, ValueError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "source_id": "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
            "release_type": args.release_type,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "SUCCESS",
        "source_id": metadata["source_id"],
        "source_registry_status": "DISCOVERED",
        "release_type": metadata["release_type"],
        "events_written": metadata["rows_seen"],
        "timezone": metadata["timezone"],
        "retrieved_at": metadata["retrieved_at"],
        "raw_file": str(raw_path),
        "snapshot_file": str(snapshot_path),
    }, indent=2, ensure_ascii=False))
    return 0

def cmd_sync_bea_release_calendar(args: argparse.Namespace) -> int:
    """Acquire the official BEA release schedule with explicit source review gate."""
    from .bea_calendar import (
        SOURCE_ID, fetch_bea_release_schedule, parse_bea_release_schedule,
        write_bea_release_snapshot,
    )
    from .economic_calendar import ReleaseCalendarError

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED", "source_id": SOURCE_ID,
            "source_registry_status": "DISCOVERED",
            "reason": "Review BEA schedule coverage, Eastern Time interpretation, terms and snapshot behavior before acquisition.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2
    settings.ensure_directories()
    retrieved_at = datetime.now(timezone.utc)
    try:
        payload, source_url = fetch_bea_release_schedule(timeout=args.timeout)
        events, metadata = parse_bea_release_schedule(
            payload, retrieved_at=retrieved_at, source_url=source_url
        )
        output_dir = settings.data_dir / "macro" / "release_calendar" / "bea"
        raw_path, snapshot_path = write_bea_release_snapshot(
            payload, events, metadata, output_dir
        )
    except (ReleaseCalendarError, OSError, ValueError) as exc:
        print(json.dumps({
            "status": "FAILED", "source_id": SOURCE_ID,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "SUCCESS", "source_id": SOURCE_ID,
        "source_registry_status": "DISCOVERED", "events_written": len(events),
        "timezone": metadata["timezone"], "retrieved_at": metadata["retrieved_at"],
        "raw_file": str(raw_path), "snapshot_file": str(snapshot_path),
    }, indent=2, ensure_ascii=False))
    return 0

def cmd_sync_bls_series(args: argparse.Namespace) -> int:
    """Acquire allowlisted BLS CPI and payroll observations through API v1."""
    from .bls_data import (
        BLSFeedError,
        fetch_bls_data,
        parse_bls_response,
        write_bls_snapshot,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "source_id": "SRC-BLS-PUBLIC-DATA-API-V1-2026-A",
            "source_registry_status": "DISCOVERED",
            "reason": "Review API endpoint, series semantics, terms, limits and release lag before acquisition.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    settings.ensure_directories()
    retrieved_at = datetime.now(timezone.utc)
    try:
        payload = fetch_bls_data(
            args.start_year, args.end_year, timeout=args.timeout
        )
        observations, metadata = parse_bls_response(
            payload,
            start_year=args.start_year,
            end_year=args.end_year,
            retrieved_at=retrieved_at,
        )
        output_dir = settings.data_dir / "macro" / "bls"
        raw_path, snapshot_path = write_bls_snapshot(
            payload, observations, metadata, output_dir
        )
    except (BLSFeedError, OSError, ValueError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "source_id": "SRC-BLS-PUBLIC-DATA-API-V1-2026-A",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "SUCCESS",
        "source_id": metadata["source_id"],
        "source_registry_status": "DISCOVERED",
        "start_year": args.start_year,
        "end_year": args.end_year,
        "observations_written": metadata["observations_written"],
        "skipped_annual_average_rows": metadata["skipped_annual_average_rows"],
        "missing_value_rows": metadata["missing_value_rows"],
        "raw_file": str(raw_path),
        "snapshot_file": str(snapshot_path),
        "retrieved_at": metadata["retrieved_at"],
    }, indent=2, ensure_ascii=False))
    return 0

def cmd_sync_treasury_rates(args: argparse.Namespace) -> int:
    """Acquire official daily Treasury nominal or real yield-curve observations."""
    from .treasury_rates import (
        TreasuryFeedError,
        fetch_treasury_xml,
        parse_treasury_rates_xml,
        write_treasury_snapshot,
    )

    if not args.source_verified:
        print(json.dumps({
            "status": "BLOCKED",
            "source_id": "SRC-TREASURY-DAILY-RATES-XML-2026-A",
            "source_registry_status": "DISCOVERED",
            "reason": "Review endpoint, field semantics, terms/licence and coverage before enabling acquisition.",
            "required_confirmation": "--source-verified",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 2

    settings.ensure_directories()
    retrieved_at = datetime.now(timezone.utc)
    try:
        payload, source_url = fetch_treasury_xml(
            args.year, args.curve, timeout=args.timeout
        )
        observations, metadata = parse_treasury_rates_xml(
            payload,
            year=args.year,
            curve=args.curve,
            retrieved_at=retrieved_at,
        )
        if metadata["source_url"] != source_url:
            raise TreasuryFeedError("Source URL changed between request and normalization")
        output_dir = (
            settings.data_dir / "macro" / "treasury_rates" / args.curve
            / f"year={args.year}"
        )
        raw_path, snapshot_path = write_treasury_snapshot(
            payload, observations, metadata, output_dir
        )
    except (TreasuryFeedError, OSError, ValueError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "source_id": "SRC-TREASURY-DAILY-RATES-XML-2026-A",
            "curve": args.curve,
            "year": args.year,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "SUCCESS",
        "source_id": metadata["source_id"],
        "curve": args.curve,
        "year": args.year,
        "retrieved_at": metadata["retrieved_at"],
        "rows_seen": metadata["rows_seen"],
        "observations_written": metadata["observations_written"],
        "missing_values_by_series": metadata["missing_values_by_series"],
        "publication_timestamp_available": metadata["publication_timestamp_available"],
        "historical_point_in_time_status": metadata["historical_point_in_time_status"],
        "raw_file": str(raw_path),
        "snapshot_file": str(snapshot_path),
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_sync_cftc_cot(args: argparse.Namespace) -> int:
    """Acquire the allowlisted CFTC gold or Nasdaq Mini futures-only COT series."""
    from .cftc_cot import CFTCFeedError, fetch_cftc_cot, parse_cftc_cot, write_cftc_cot_snapshot
    source_id="SRC-CFTC-COT-PUBLIC-API-2026-A"
    if not args.source_verified:
        print(json.dumps({"status":"BLOCKED","source_id":source_id,
            "source_registry_status":"DISCOVERED",
            "reason":"Review report taxonomy, exact contract mapping, source terms, date/availability semantics and snapshot behavior.",
            "required_confirmation":"--source-verified"},indent=2,ensure_ascii=False),file=sys.stderr)
        return 2
    settings.ensure_directories()
    try:
        payload,source_url=fetch_cftc_cot(args.report,timeout=args.timeout)
        retrieved_at=datetime.now(timezone.utc)
        rows,metadata=parse_cftc_cot(payload,report_key=args.report,
            retrieved_at=retrieved_at,source_url=source_url)
        raw_path,snapshot_path,inserted=write_cftc_cot_snapshot(
            payload,rows,metadata,settings.data_dir/"positioning"/"cftc")
    except (CFTCFeedError,OSError,ValueError) as exc:
        print(json.dumps({"status":"FAILED","source_id":source_id,
            "report":args.report,"error":f"{type(exc).__name__}: {exc}"},
            indent=2,ensure_ascii=False),file=sys.stderr)
        return 1
    print(json.dumps({"status":"SUCCESS","source_id":source_id,
        "source_registry_status":"DISCOVERED","report":metadata["report_key"],
        "report_type":metadata["report_type"],"contract_market_code":metadata["contract_market_code"],
        "row_count":metadata["row_count"],"retrieved_at":metadata["retrieved_at"],
        "snapshot_inserted":inserted,"raw_file":str(raw_path),
        "snapshot_file":str(snapshot_path),"release_timestamp_inferred":False,
        "execution_authorized":False,"order_submission_allowed":False,
        "live_trading_enabled":False},indent=2,ensure_ascii=False))
    return 0

def cmd_status(_: argparse.Namespace) -> int:
    settings.ensure_directories()
    store = SQLiteStore(settings.database_path)
    store.initialize()
    print(json.dumps({
        "application": "Market Intelligence & Adaptive Trading",
        "version": "0.1.0",
        "runtime": "local",
        "database": str(settings.database_path),
        "market_data_dir": str(settings.market_data_dir),
        "storage": store.counts(),
        "configured_symbols": list(settings.default_symbols),
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_mt5_check(_: argparse.Namespace) -> int:
    from .mt5_adapter import MT5Adapter, MT5Unavailable, classify_mt5_error
    adapter = MT5Adapter(settings.mt5_terminal_path)
    try:
        adapter.connect()
        # Keep this diagnostic free of broker, server, currency, and account data.
        print(json.dumps({
            "connected": True,
            "data_access": "READ_ONLY",
            "order_submission_allowed": False,
            "live_trading_enabled": False,
        }, indent=2, ensure_ascii=False))
        return 0
    except MT5Unavailable as exc:
        code, category, _ = classify_mt5_error((exc.error_code, ""))
        print(json.dumps({
            "connected": False,
            "error_code": code,
            "error_category": category if code is not None else "MT5_UNAVAILABLE",
            "data_access": "NONE",
            "order_submission_allowed": False,
            "live_trading_enabled": False,
        }, indent=2, ensure_ascii=False))
        return 2
    finally:
        adapter.close()


def cmd_import_candles_csv(args: argparse.Namespace) -> int:
    from .external_ohlc_csv import ExternalOHLCImportError, import_ohlc_csv

    try:
        report = import_ohlc_csv(
            args.input,
            symbol=args.symbol,
            timeframe=args.timeframe,
            source_id=args.source_id,
            provider=args.provider,
            timestamp_timezone=args.timestamp_timezone,
            timestamps_are_bar_open=args.timestamps_are_bar_open,
            volume_semantics=args.volume_semantics,
            archive_root=args.archive_root or settings.data_dir / "market_imports",
        )
    except (ExternalOHLCImportError, OSError, ValueError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "execution_authorized": False,
            "order_submission_allowed": False,
            "live_trading_enabled": False,
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    from .mt5_adapter import MT5Adapter, gap_candidates, save_parquet, utc_now
    from .quality import validate_ohlc

    settings.ensure_directories()
    store = SQLiteStore(settings.database_path)
    store.initialize()
    started = utc_now()
    adapter = MT5Adapter(settings.mt5_terminal_path)
    frame = None
    output_paths = []
    phase = "STARTED"
    sync_recorded = False
    try:
        adapter.connect()
        cursor = store.get_sync_cursor("MT5_BROKER_CFD", args.symbol, args.timeframe)
        info, frame, fetch_meta = adapter.fetch_rates(
            args.symbol, args.timeframe, args.bars, last_closed_bar_time=cursor
        )
        phase = "FETCHED"
        from .dataset_pipeline import build_dataset
        dataset_frame, dataset_report = build_dataset([frame], symbol=args.symbol, timeframe=args.timeframe)
        quality = validate_ohlc(dataset_frame)
        if not quality.accepted:
            raise ValueError("Controllo qualità OHLC fallito: " + "; ".join(quality.errors))
        phase = "VALIDATED"
        context = adapter.account_context()
        output_paths = save_parquet(dataset_frame, settings.market_data_dir, args.symbol, args.timeframe)
        if not isinstance(output_paths, (list, tuple)) or not output_paths:
            raise RuntimeError("Parquet persistence returned no output paths; sync cursor remains held")
        if any(not Path(path).exists() for path in output_paths):
            raise RuntimeError("Parquet persistence reported a path that does not exist")
        from .provenance import build_lineage_manifest
        from .manifest_export import export_dataset_manifest
        dataset_report["lineage"] = build_lineage_manifest(
            dataset_fingerprint=dataset_report["assembly"]["fingerprint_sha256"],
            sources=[{"source_id": "MT5_BROKER_CFD",
                      "content_sha256": dataset_report["assembly"]["fingerprint_sha256"],
                      "provider": context.get("company") or "MT5",
                      "instrument": args.symbol}],
            transformations=[{"name": "mt5_sync_dataset_pipeline", "version": "cli-sync/0.1",
                             "parameters": {"timeframe": args.timeframe}}],
            retrieved_at=started,
        )
        manifest_path = Path(output_paths[0]).with_suffix(".manifest.json")
        export_dataset_manifest(dataset_report, manifest_path)
        from .manifest_loader import load_checked_manifest
        from .dataset_manifest_consistency import validate_dataset_manifest_consistency
        checked_manifest = load_checked_manifest(manifest_path)
        validate_dataset_manifest_consistency(checked_manifest)
        phase = "PERSISTED"
        store.record_instrument(
            broker=context.get("company") or "MT5", server=context.get("server"),
            symbol=args.symbol, info=info, observed_at=utc_now(),
        )
        last_closed = frame["time"].iloc[-1].isoformat()
        cursor_advance_allowed = _cursor_advance_allowed(fetch_meta)
        sync_status = "SUCCESS" if cursor_advance_allowed else "PARTIAL_CURSOR_HELD"
        phase = "CURSOR_ADVANCED" if cursor_advance_allowed else "CURSOR_HELD"
        store.record_sync_and_advance_cursor((
            "MT5_BROKER_CFD", args.symbol, args.timeframe, args.bars, len(frame),
            frame["time"].iloc[0].isoformat(), last_closed,
            ";".join(str(path) for path in output_paths), sync_status,
            None if cursor_advance_allowed else "Incremental fetch reached the adapter cap; cursor was not advanced.",
            started, utc_now(),
        ), source="MT5_BROKER_CFD", symbol=args.symbol, timeframe=args.timeframe,
        last_closed_bar_time=last_closed, updated_at=utc_now(),
        advance_cursor=cursor_advance_allowed,
        )
        sync_recorded = True
        print(json.dumps({
            "status": sync_status, "symbol": args.symbol, "timeframe": args.timeframe,
            "requested_bars": args.bars, "received_bars": len(frame),
            "first_timestamp": frame["time"].iloc[0].isoformat(),
            "last_timestamp": last_closed, "source": "MT5_BROKER_CFD",
            "parquet_partitions": [str(path) for path in output_paths],
            "quality": quality.to_dict(), "dataset_pipeline": dataset_report,
            "manifest_path": str(manifest_path), "fetch": fetch_meta,
            "gap_candidates": gap_candidates(frame, args.timeframe),
            "sync_cursor": last_closed if cursor_advance_allowed else cursor,
        }, indent=2, ensure_ascii=False))
        return 0 if cursor_advance_allowed else 2
    except Exception as exc:
        if not sync_recorded:
            try:
                received, first_timestamp, last_timestamp, output_path, error = (
                    _sync_failure_metadata(frame, output_paths, phase, exc)
                )
                store.record_sync((
                    "MT5_BROKER_CFD", args.symbol, args.timeframe, args.bars, received,
                    first_timestamp, last_timestamp, output_path, "FAILED", error,
                    started, utc_now(),
                ))
            except Exception:
                pass
        print(f"Sincronizzazione fallita: {exc}", file=sys.stderr)
        return 1
    finally:
        adapter.close()


def cmd_analyze_features(args: argparse.Namespace) -> int:
    import pandas as pd
    from .features import compute_quantitative_features
    from .structure import classify_swings, detect_structure_breaks
    from .liquidity import (
        build_previous_period_levels, build_swing_liquidity_levels,
        track_liquidity_level_states,
    )
    from .sessions import build_session_levels
    from .fvg import detect_fair_value_gaps, track_fvg_interactions
    from .evidence_graph import build_evidence_graph
    from .evidence_bundle import build_directional_evidence_bundles
    from .scenario_engine import evaluate_scenarios
    from .methodology_runtime import evaluate_methodology_rules
    from .vwap import build_session_vwap
    from .volume_profile import build_session_bar_volume_profile
    from .tpo_profile import build_session_bar_range_tpo
    from .initial_balance import build_session_initial_balance
    from .initial_balance_extensions import measure_ib_extensions
    from .value_migration import measure_value_migration
    from .auction_context import build_auction_context
    from .market_state import build_market_state, write_market_state
    from .regime import classify_market_regime
    from .mt5_adapter import utc_now
    from .quality import validate_ohlc

    if args.bars < 0:
        print("--bars non può essere negativo", file=sys.stderr)
        return 2
    settings.ensure_directories()
    store = SQLiteStore(settings.database_path)
    store.initialize()
    safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
    source_dir = settings.market_data_dir / "ohlc" / safe_symbol / args.timeframe
    files = sorted(source_dir.glob("date=*/bars.parquet"))
    if not files:
        print(f"Nessun archivio OHLC trovato: {source_dir}", file=sys.stderr)
        return 1
    frame = pd.concat([pd.read_parquet(path) for path in files], ignore_index=True)
    frame["time"] = pd.to_datetime(frame["time"], utc=True)
    frame = frame.sort_values("time").drop_duplicates("time", keep="last")
    if args.bars:
        frame = frame.tail(args.bars).reset_index(drop=True)
    quality = validate_ohlc(frame)
    if not quality.accepted:
        print("Controllo qualità OHLC fallito: " + "; ".join(quality.errors), file=sys.stderr)
        return 1
    try:
        features, swings = compute_quantitative_features(
            frame, swing_left=args.swing_left, swing_right=args.swing_right,
            atr_period=args.atr_period, volatility_period=args.volatility_period,
        )
        swings = classify_swings(swings)
        structure_events = detect_structure_breaks(features, swings)
        previous_levels = build_previous_period_levels(frame)
        atr_column = f"atr_{args.atr_period}"
        swing_pools = build_swing_liquidity_levels(
            features, swings, tick_size=args.tick_size,
            tolerance_ticks=args.liquidity_tolerance_ticks,
            atr_column=atr_column, tolerance_atr=args.liquidity_tolerance_atr,
        )
        liquidity_states = track_liquidity_level_states(features, swing_pools)
        fvg_input = frame.copy()
        fvg_input["timeframe"] = args.timeframe
        fvg_input["source"] = "MT5_BROKER_CFD"
        fvg_events = detect_fair_value_gaps(fvg_input)
        fvg_interactions = track_fvg_interactions(fvg_input, fvg_events)
        session_config = {}
        if args.sessions_config:
            config_path = Path(args.sessions_config)
            if not config_path.exists():
                raise ValueError(f"Session config not found: {config_path}")
            session_payload = json.loads(config_path.read_text(encoding="utf-8"))
            session_config = session_payload.get("sessions", {})
        session_levels = build_session_levels(frame, session_config)
        all_reference_levels = pd.concat(
            [previous_levels, session_levels], ignore_index=True, sort=False
        )
        regime_frame = classify_market_regime(
            features, efficiency_period=args.regime_efficiency_period,
            volatility_baseline_period=args.regime_baseline_period,
        )
        analysis_as_of = utc_now()
        vwap_references = (
            build_session_vwap(
                frame, session_config, instrument=args.symbol,
                as_of=analysis_as_of, volume_column="tick_volume",
                volume_type="BROKER_TICK_VOLUME",
                volume_source=(
                    "MT5_BROKER_CFD:"
                    + str(frame["broker_server"].iloc[-1])
                    if "broker_server" in frame.columns
                    and pd.notna(frame["broker_server"].iloc[-1])
                    and str(frame["broker_server"].iloc[-1]).strip()
                    else "MT5_BROKER_CFD:SERVER_UNVERIFIED"
                ),
            )
            if session_config else pd.DataFrame()
        )
        bar_volume_profile = pd.DataFrame()
        if args.profile_config:
            profile_path = Path(args.profile_config)
            if not profile_path.exists():
                raise ValueError(f"Volume profile config not found: {profile_path}")
            profile_payload = json.loads(profile_path.read_text(encoding="utf-8"))
            if not isinstance(profile_payload, dict) or profile_payload.get("schema_version") != "bar-volume-profile-config/0.1.0":
                raise ValueError("Unsupported bar volume profile config schema_version")
            if not session_config:
                raise ValueError("Bar volume profile requires --sessions-config with explicit session windows")
            profile_volume_column = profile_payload.get("volume_column", "tick_volume")
            profile_volume_type = profile_payload.get("volume_type")
            profile_volume_source = (
                "MT5_BROKER_CFD:" + str(frame["broker_server"].iloc[-1])
                if "broker_server" in frame.columns
                and pd.notna(frame["broker_server"].iloc[-1])
                and str(frame["broker_server"].iloc[-1]).strip()
                else "MT5_BROKER_CFD:SERVER_UNVERIFIED"
            )
            bar_volume_profile = build_session_bar_volume_profile(
                frame, session_config, instrument=args.symbol,
                as_of=analysis_as_of,
                tick_size=profile_payload.get("tick_size"),
                row_size_ticks=profile_payload.get("row_size_ticks", 1),
                volume_column=profile_volume_column,
                volume_type=profile_volume_type,
                volume_source=profile_volume_source,
                price_basis=profile_payload.get("price_basis", "typical"),
                value_area_percent=profile_payload.get("value_area_percent", 0.70),
                tie_break=profile_payload.get("tie_break", "LOWEST_PRICE"),
            )
        bar_range_tpo = pd.DataFrame()
        if args.tpo_config:
            tpo_path = Path(args.tpo_config)
            if not tpo_path.exists():
                raise ValueError(f"TPO config not found: {tpo_path}")
            tpo_payload = json.loads(tpo_path.read_text(encoding="utf-8"))
            if not isinstance(tpo_payload, dict) or tpo_payload.get("schema_version") != "bar-range-tpo-config/0.1.0":
                raise ValueError("Unsupported bar-range TPO config schema_version")
            if not session_config:
                raise ValueError("TPO proxy requires --sessions-config with explicit session windows")
            tpo_source = (
                "MT5_BROKER_CFD:" + str(frame["broker_server"].iloc[-1])
                if "broker_server" in frame.columns
                and pd.notna(frame["broker_server"].iloc[-1])
                and str(frame["broker_server"].iloc[-1]).strip()
                else "MT5_BROKER_CFD:SERVER_UNVERIFIED"
            )
            bar_range_tpo = build_session_bar_range_tpo(
                frame, session_config, instrument=args.symbol,
                as_of=analysis_as_of,
                tick_size=tpo_payload.get("tick_size"),
                bracket_minutes=tpo_payload.get("bracket_minutes", 30),
                row_size_ticks=tpo_payload.get("row_size_ticks", 1),
                value_area_percent=tpo_payload.get("value_area_percent", 0.70),
                tie_break=tpo_payload.get("tie_break", "LOWEST_PRICE"),
                source=tpo_source,
            )
        initial_balance = pd.DataFrame()
        if args.initial_balance_config:
            ib_path = Path(args.initial_balance_config)
            if not ib_path.exists():
                raise ValueError(f"Initial Balance config not found: {ib_path}")
            ib_payload = json.loads(ib_path.read_text(encoding="utf-8"))
            if not isinstance(ib_payload, dict) or ib_payload.get("schema_version") != "initial-balance-config/0.1.0":
                raise ValueError("Unsupported Initial Balance config schema_version")
            if not session_config:
                raise ValueError("Initial Balance requires --sessions-config with explicit session windows")
            ib_source = (
                "MT5_BROKER_CFD:" + str(frame["broker_server"].iloc[-1])
                if "broker_server" in frame.columns
                and pd.notna(frame["broker_server"].iloc[-1])
                and str(frame["broker_server"].iloc[-1]).strip()
                else "MT5_BROKER_CFD:SERVER_UNVERIFIED"
            )
            initial_balance = build_session_initial_balance(
                frame, session_config, instrument=args.symbol,
                as_of=analysis_as_of,
                initial_balance_minutes=ib_payload.get("initial_balance_minutes", 60),
                bar_interval_minutes=ib_payload.get("bar_interval_minutes"),
                tick_size=ib_payload.get("tick_size"),
                source=ib_source,
            )
        initial_balance_extensions = pd.DataFrame()
        if not initial_balance.empty:
            initial_balance_extensions = measure_ib_extensions(
                initial_balance, frame, as_of=analysis_as_of,
            )
        profile_inputs = pd.concat([bar_volume_profile, bar_range_tpo], ignore_index=True) if not bar_volume_profile.empty or not bar_range_tpo.empty else pd.DataFrame()
        value_migration = measure_value_migration(profile_inputs, as_of=analysis_as_of) if not profile_inputs.empty else pd.DataFrame()
        auction_context = build_auction_context(profile_inputs, value_migration, instrument=args.symbol, as_of=analysis_as_of, current_price=float(frame["close"].iloc[-1]))
        evidence_graph = build_evidence_graph(
            {
                "swing_points": swings,
                "structure_events": structure_events,
                "fair_value_gaps": fvg_events,
                "fvg_interactions": fvg_interactions,
                "liquidity_pools": swing_pools,
                "liquidity_state_events": liquidity_states,
                "reference_levels": all_reference_levels,
                "vwap_references": vwap_references,
                "bar_volume_profile": bar_volume_profile,
                "bar_range_tpo": bar_range_tpo,
                "initial_balance": initial_balance,
                "initial_balance_extensions": initial_balance_extensions,
            },
            as_of=analysis_as_of, instrument=args.symbol, timeframe=args.timeframe,
        )
        evidence_bundles = build_directional_evidence_bundles(
            evidence_graph,
            required_sources=(
                "swing_points", "structure_events", "fair_value_gaps",
                "fvg_interactions", "liquidity_pools",
                "liquidity_state_events", "reference_levels",
            ),
        )
        scenario_definitions = _load_scenario_definitions(args.scenarios_config)
        scenarios = evaluate_scenarios(evidence_graph, scenario_definitions)
        methodology_rules = _load_methodology_runtime_rules(args.methodologies_config)
        methodology_assessments = (
            evaluate_methodology_rules(
                evidence_graph, methodology_rules,
                instrument=args.symbol, timeframe=args.timeframe,
            )["assessments"]
            if methodology_rules else []
        )
        snapshot = build_market_state(
            frame, features, swings, structure_events, previous_levels,
            reference_levels=all_reference_levels,
            instrument=args.symbol, as_of=analysis_as_of, regime_frame=regime_frame,
            broker=str(frame["broker_server"].iloc[-1]) if "broker_server" in frame.columns else None,
            data_quality="PASSED_LOCAL_OHLC_VALIDATION",
            missing_information=["Broker trading calendar", "Session definitions", "Tick and spread history"],
            liquidity_pools=swing_pools, liquidity_state_events=liquidity_states,
            fvg_events=fvg_events, fvg_interactions=fvg_interactions,
            evidence_graph=evidence_graph, evidence_bundles=evidence_bundles,
            scenarios=scenarios, methodology_assessments=methodology_assessments,
            vwap_references=vwap_references,
            bar_volume_profile=bar_volume_profile,
            bar_range_tpo=bar_range_tpo,
            initial_balance=initial_balance,
            initial_balance_extensions=initial_balance_extensions,
            auction_context=auction_context,
        )
    except ValueError as exc:
        print(f"Analisi MIE fallita: {exc}", file=sys.stderr)
        return 1

    output_dir = settings.market_data_dir / "features" / safe_symbol / args.timeframe
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "feature_file": (features, "feature_bars.parquet"),
        "swing_file": (swings, "swing_events.parquet"),
        "structure_file": (structure_events, "structure_events.parquet"),
        "previous_period_levels_file": (previous_levels, "previous_period_levels.parquet"),
        "session_levels_file": (session_levels, "session_levels.parquet"),
        "swing_liquidity_pools_file": (swing_pools, "swing_liquidity_pools.parquet"),
        "liquidity_state_events_file": (liquidity_states, "liquidity_state_events.parquet"),
        "fvg_file": (fvg_events, "fvg_events.parquet"),
        "vwap_file": (vwap_references, "vwap_references.parquet"),
        "bar_volume_profile_file": (bar_volume_profile, "bar_volume_profile.parquet"),
        "bar_range_tpo_file": (bar_range_tpo, "bar_range_tpo.parquet"),
        "value_migration_file": (value_migration, "value_migration.parquet"),
        "initial_balance_file": (initial_balance, "initial_balance.parquet"),
        "initial_balance_extensions_file": (initial_balance_extensions, "initial_balance_extensions.parquet"),
        "fvg_interactions_file": (fvg_interactions, "fvg_interactions.parquet"),
        "regime_file": (regime_frame, "regime_bars.parquet"),
    }
    written = {}
    for key, (data, filename) in outputs.items():
        target = output_dir / filename
        temporary = target.with_suffix(target.suffix + ".tmp")
        data.to_parquet(temporary, index=False)
        temporary.replace(target)
        written[key] = str(target)

    snapshot_path = output_dir / "market_state.json"
    write_market_state(snapshot, snapshot_path)
    snapshot_id = store.record_market_state(snapshot)

    print(json.dumps({
        "status": "SUCCESS", "symbol": args.symbol, "timeframe": args.timeframe,
        "input_bars": len(frame), "confirmed_swings": len(swings),
        "structure_events": len(structure_events), "previous_period_levels": len(previous_levels),
        "swing_liquidity_pools": len(swing_pools), "liquidity_state_events": len(liquidity_states),
        "session_levels": len(session_levels), "fair_value_gaps": len(fvg_events), "fvg_interactions": len(fvg_interactions),
        "evidence_graph_nodes": evidence_graph["node_count"],
        "evidence_graph_edges": evidence_graph["edge_count"],
        "evidence_bundles": len(evidence_bundles),
        "scenarios": len(scenarios),
        "methodology_assessments": len(methodology_assessments),
        "vwap_references": len(vwap_references),
        "bar_volume_profile_bins": len(bar_volume_profile),
        "bar_range_tpo_bins": len(bar_range_tpo),
        "value_migration_records": len(value_migration),
        "auction_context_status": auction_context["status"],
        "auction_context_profile_count": len(auction_context["profiles"]),
        "initial_balance_sessions": len(initial_balance),
        "initial_balance_extensions": len(initial_balance_extensions),
        "initial_balance_status": (str(initial_balance["status"].iloc[-1]) if not initial_balance.empty else "NOT_CONFIGURED"),
        "bar_range_tpo_namespace": (str(bar_range_tpo["metric_namespace"].iloc[0]) if not bar_range_tpo.empty else "NOT_CONFIGURED"),
        "bar_volume_profile_namespace": (str(bar_volume_profile["metric_namespace"].iloc[0]) if not bar_volume_profile.empty else "NOT_CONFIGURED"),
        "methodology_applicability": [
            item["applicability"] for item in methodology_assessments
        ],
        "latest_regime": str(regime_frame["regime"].iloc[-1]),
        "snapshot_id": snapshot_id,
        "parameters": {
            "swing_left": args.swing_left, "swing_right": args.swing_right,
            "atr_period": args.atr_period, "volatility_period": args.volatility_period,
        },
        **written, "market_state_file": str(snapshot_path),
        "temporal_rule": "All derived events/levels are usable only from their available_at timestamp.",
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_analyze_mtf(args: argparse.Namespace) -> int:
    import pandas as pd
    from .multi_timeframe import build_multi_timeframe_context, write_multi_timeframe_context
    from .market_history import build_multi_timeframe_market_history
    from .evidence_graph import merge_evidence_graphs
    from .evidence_bundle import build_directional_evidence_bundles
    from .scenario_engine import evaluate_scenarios
    from .methodology_runtime import evaluate_methodology_rules
    from .forecast_integration import persist_scenario_ledger_records
    from .mt5_adapter import utc_now

    if args.record_forecast_ledger and args.as_of is not None:
        print("--record-forecast-ledger richiede il cutoff corrente predefinito; non può registrare replay storici come forecast live", file=sys.stderr)
        return 2
    if args.record_forecast_ledger and not args.scenarios_config:
        print("--record-forecast-ledger richiede --scenarios-config", file=sys.stderr)
        return 2
    settings.ensure_directories()
    safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
    as_of = args.as_of or utc_now()
    frames, events, evidence_graphs = {}, {}, {}
    missing = []
    missing_evidence_graphs = []
    for timeframe in [item.strip().upper() for item in args.timeframes.split(",") if item.strip()]:
        folder = settings.market_data_dir / "features" / safe_symbol / timeframe
        feature_path = folder / "regime_bars.parquet"
        structure_path = folder / "structure_events.parquet"
        if not feature_path.exists():
            missing.append(timeframe)
            continue
        frames[timeframe] = pd.read_parquet(feature_path)
        events[timeframe] = (
            pd.read_parquet(structure_path) if structure_path.exists() else pd.DataFrame()
        )
        graph_path = folder / "market_state.json"
        if graph_path.exists():
            graph_snapshot = json.loads(graph_path.read_text(encoding="utf-8"))
            graph = graph_snapshot.get("evidence_graph")
            if isinstance(graph, dict):
                evidence_graphs[timeframe] = graph
            else:
                missing_evidence_graphs.append(timeframe)
        else:
            missing_evidence_graphs.append(timeframe)
    if not frames:
        print("Nessun archivio feature disponibile per i timeframe richiesti", file=sys.stderr)
        return 1
    try:
        context = build_multi_timeframe_context(frames, as_of=as_of, structure_events=events)
        context["historical_context"] = build_multi_timeframe_market_history(
            frames,
            as_of=as_of,
            lookback_days=args.history_days,
            calendar_timezone=args.history_timezone,
        )
    except ValueError as exc:
        print(f"Analisi multi-timeframe fallita: {exc}", file=sys.stderr)
        return 1
    context["instrument"] = args.symbol
    context["missing_timeframes"] = missing
    try:
        merged_graph = merge_evidence_graphs(
            evidence_graphs, as_of=context["as_of"], instrument=args.symbol,
        )
        context["evidence_graph"] = merged_graph
        context["evidence_bundles"] = build_directional_evidence_bundles(
            merged_graph,
            required_sources=(
                "swing_points", "structure_events", "fair_value_gaps",
                "fvg_interactions", "liquidity_pools",
                "liquidity_state_events", "reference_levels",
            ),
        )
        scenario_definitions = _load_scenario_definitions(args.scenarios_config)
        context["scenarios"] = evaluate_scenarios(merged_graph, scenario_definitions)
        context["scenario_evaluation_status"] = (
            "CONFIGURED" if args.scenarios_config else "NOT_CONFIGURED"
        )
        methodology_rules = _load_methodology_runtime_rules(args.methodologies_config)
        methodology_result = (
            evaluate_methodology_rules(
                merged_graph, methodology_rules,
                instrument=args.symbol, timeframe="MULTI",
            )
            if methodology_rules else None
        )
        context["methodology_assessments"] = (
            methodology_result["assessments"] if methodology_result else []
        )
        context["methodology_evaluation_status"] = (
            "CONFIGURED" if methodology_result else "NOT_CONFIGURED"
        )
    except ValueError as exc:
        print(f"Aggregazione evidenze multi-timeframe fallita: {exc}", file=sys.stderr)
        return 1
    context["missing_evidence_graph_timeframes"] = missing_evidence_graphs
    if args.record_forecast_ledger:
        try:
            issued_at = utc_now()
            ledger_root = settings.data_dir / "forecast_ledger"
            context["forecast_ledger"] = {
                "status": "RECORDED",
                "root": str(ledger_root),
                "records": persist_scenario_ledger_records(
                    str(ledger_root), context, scenario_definitions, issued_at=issued_at,
                ),
            }
        except (ValueError, OSError) as exc:
            print(f"Registrazione Forecast Ledger fallita: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    else:
        context["forecast_ledger"] = {"status": "NOT_REQUESTED", "records": []}
    from .market_briefing import build_market_briefing
    context["market_briefing"] = build_market_briefing(context)
    from .decision_assessment import assess_decision_context
    graph_nodes = context.get("evidence_graph", {}).get("nodes", [])
    decision_envelope = {
        "instrument": context["instrument"],
        "as_of": context["as_of"],
        "briefing": context["market_briefing"],
        "scenarios": context.get("scenarios", []),
        "evidence_refs": [
            {"ref_id": node.get("node_id"), "available_at": node.get("available_at")}
            for node in graph_nodes if isinstance(node, dict)
        ],
    }
    context["decision_assessment"] = assess_decision_context(decision_envelope)
    assessment_target = settings.market_data_dir / "features" / safe_symbol / "decision_assessment.json"
    assessment_temp = assessment_target.with_suffix(assessment_target.suffix + ".tmp")
    assessment_temp.parent.mkdir(parents=True, exist_ok=True)
    assessment_temp.write_text(
        json.dumps(context["decision_assessment"], indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    assessment_temp.replace(assessment_target)
    briefing_target = settings.market_data_dir / "features" / safe_symbol / "market_briefing.json"
    briefing_temp = briefing_target.with_suffix(briefing_target.suffix + ".tmp")
    briefing_temp.write_text(json.dumps(context["market_briefing"], indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    briefing_temp.replace(briefing_target)
    target = settings.market_data_dir / "features" / safe_symbol / "multi_timeframe_context.json"
    write_multi_timeframe_context(context, target)
    print(json.dumps({
        "status": "SUCCESS", "instrument": args.symbol, "as_of": context["as_of"],
        "alignment": context["alignment"],
        "historical_context_timeframes": {
            timeframe: {
                "status": history["status"],
                "closed_bar_count": history["closed_bar_count"],
                "daily_periods": len(history["daily"]),
                "weekly_periods": len(history["weekly"]),
                "monthly_periods": len(history["monthly"]),
            }
            for timeframe, history in context["historical_context"]["timeframes"].items()
        },
        "available_timeframes": [
            timeframe for timeframe, state in context["timeframes"].items()
            if state["status"] == "AVAILABLE"
        ],
        "missing_timeframes": missing,
        "evidence_graph_nodes": merged_graph["node_count"],
        "evidence_graph_edges": merged_graph["edge_count"],
        "evidence_bundles": len(context["evidence_bundles"]),
        "scenario_evaluation_status": context["scenario_evaluation_status"],
        "scenarios": len(context["scenarios"]),
        "methodology_evaluation_status": context["methodology_evaluation_status"],
        "methodology_assessments": len(context["methodology_assessments"]),
        "methodology_applicability": [
            item["applicability"] for item in context["methodology_assessments"]
        ],
        "scenario_statuses": [item["status"] for item in context["scenarios"]],
        "forecast_ledger_status": context["forecast_ledger"]["status"],
        "forecast_ledger_records": len(context["forecast_ledger"]["records"]),
        "decision_assessment": context["decision_assessment"]["classification"],
        "decision_assessment_file": str(assessment_target),
        "missing_evidence_graph_timeframes": missing_evidence_graphs,
        "output_file": str(target),
    }, indent=2, ensure_ascii=False))
    return 0



def cmd_evaluate_forecast(args: argparse.Namespace) -> int:
    """Evaluate one frozen forecast against local closed-bar history only."""
    import pandas as pd
    from .forecast_ledger import load_forecast
    from .outcome_evaluator import evaluate_and_record_outcome
    from .mt5_adapter import utc_now

    settings.ensure_directories()
    ledger_root = settings.data_dir / "forecast_ledger"
    try:
        forecast = load_forecast(ledger_root, args.forecast_id)
        timeframe = forecast["evaluation"]["timeframe"]
        safe_symbol = "".join(
            ch if ch.isalnum() or ch in "-_" else "_" for ch in forecast["instrument"]
        )
        source = (
            settings.market_data_dir / "features" / safe_symbol / timeframe
            / "regime_bars.parquet"
        )
        if not source.exists():
            raise ValueError(f"No local feature archive for evaluation timeframe: {source}")
        bars = pd.read_parquet(source)
        result = evaluate_and_record_outcome(
            ledger_root,
            args.forecast_id,
            bars,
            evaluated_at=args.evaluated_at or utc_now(),
        )
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "forecast_id": args.forecast_id,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    outcome = result["outcome"]
    print(json.dumps({
        "status": "RECORDED",
        "forecast_id": outcome["forecast_id"],
        "outcome_id": outcome["outcome_id"],
        "outcome_status": outcome["outcome_status"],
        "evaluated_at": outcome["evaluated_at"],
        "outcome_file": result["path"],
        "profitability_assessment": outcome["result"].get(
            "profitability_assessment", "NOT_EVALUATED"
        ),
    }, indent=2, ensure_ascii=False))
    return 0



def cmd_replay_scenarios(args: argparse.Namespace) -> int:
    """Replay configured scenarios over local archives at historical availability cutoffs."""
    import hashlib
    import pandas as pd
    from .replay import build_scenario_replay, write_replay_report
    from .bls_data import BLSFeedError, load_bls_snapshots
    from .treasury_rates import TreasuryFeedError, load_treasury_snapshots

    settings.ensure_directories()
    safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
    timeframes = [item.strip().upper() for item in args.timeframes.split(",") if item.strip()]
    if not timeframes or len(set(timeframes)) != len(timeframes):
        print("--timeframes deve contenere timeframe distinti", file=sys.stderr)
        return 2
    frames, events, graphs, input_hashes = {}, {}, {}, {}

    def file_hash(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    try:
        definitions = _load_scenario_definitions(args.scenarios_config)
        treasury_root = settings.data_dir / "macro" / "treasury_rates"
        bls_root = settings.data_dir / "macro" / "bls"
        release_calendar_root = (
            settings.data_dir / "macro" / "release_calendar" / "bls"
        )
        treasury_observations, _treasury_archive = load_treasury_snapshots(
            treasury_root, as_of=None
        )
        bls_observations, _bls_archive = load_bls_snapshots(bls_root, as_of=None)
        macro_observations = treasury_observations + bls_observations
        release_events, _release_archive = load_bls_release_snapshots(
            release_calendar_root, as_of=None
        )
        release_schedule_snapshots = _release_archive.get("schedule_snapshots", [])
        for archive_name, archive_root in (
            ("treasury", treasury_root), ("bls", bls_root),
            ("release_calendar", release_calendar_root),
        ):
            if archive_root.exists():
                for archive_file in sorted(archive_root.rglob("*")):
                    if archive_file.is_file() and not archive_file.is_symlink():
                        relative = archive_file.relative_to(settings.data_dir).as_posix()
                        input_hashes[f"macro:{archive_name}:{relative}"] = file_hash(
                            archive_file
                        )
        config_path = Path(args.scenarios_config)
        input_hashes["scenario_config"] = file_hash(config_path)
        for timeframe in timeframes:
            folder = settings.market_data_dir / "features" / safe_symbol / timeframe
            feature_path = folder / "regime_bars.parquet"
            graph_path = folder / "market_state.json"
            structure_path = folder / "structure_events.parquet"
            if not feature_path.exists():
                raise ValueError(f"Missing feature archive for {timeframe}: {feature_path}")
            if not graph_path.exists():
                raise ValueError(f"Missing evidence graph snapshot for {timeframe}: {graph_path}")
            frames[timeframe] = pd.read_parquet(feature_path)
            input_hashes[f"{timeframe}:features"] = file_hash(feature_path)
            if structure_path.exists():
                events[timeframe] = pd.read_parquet(structure_path)
                input_hashes[f"{timeframe}:structure"] = file_hash(structure_path)
            else:
                events[timeframe] = pd.DataFrame()
                input_hashes[f"{timeframe}:structure"] = "MISSING"
            graph_snapshot = json.loads(graph_path.read_text(encoding="utf-8"))
            graph = graph_snapshot.get("evidence_graph")
            if not isinstance(graph, dict):
                raise ValueError(f"Invalid evidence graph snapshot for {timeframe}")
            graphs[timeframe] = graph
            input_hashes[f"{timeframe}:evidence_graph"] = file_hash(graph_path)

        report = build_scenario_replay(
            instrument=args.symbol,
            timeframe_frames=frames,
            structure_events=events,
            evidence_graphs=graphs,
            scenario_definitions=definitions,
            start_at=args.start_at,
            end_at=args.end_at,
            clock_timeframe=args.clock_timeframe,
            step_bars=args.step_bars,
            max_snapshots=args.max_snapshots,
            input_hashes=input_hashes,
            macro_observations=macro_observations,
            release_schedule_snapshots=release_schedule_snapshots,
        )
        target = (
            settings.data_dir / "replays" / safe_symbol
            / f"{report['replay_id']}.json"
        )
        write_replay_report(report, target)
    except (
        ValueError, OSError, KeyError, json.JSONDecodeError,
        BLSFeedError, TreasuryFeedError, ReleaseCalendarError,
    ) as exc:
        print(json.dumps({
            "status": "FAILED",
            "instrument": args.symbol,
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "SUCCESS",
        "replay_id": report["replay_id"],
        "instrument": args.symbol,
        "snapshot_count": report["snapshot_count"],
        "episode_count": report["episode_count"],
        "macro_observations_loaded": len(macro_observations),
        "release_events_loaded": len(release_events),
        "release_schedule_snapshots_loaded": len(release_schedule_snapshots),
        "release_calendar_included": report["parameters"]["release_calendar_included"],
        "macro_context_included": report["parameters"]["macro_observations_included"],
        "scenario_status_counts": report["scenario_status_counts"],
        "output_file": str(target),
    }, indent=2, ensure_ascii=False))
    return 0





def cmd_record_decision(args: argparse.Namespace) -> int:
    """Persist an explicit human/system decision from a JSON record."""
    from .decision_memory import record_decision

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        path = record_decision(
            settings.data_dir, payload, forecast_root=settings.data_dir / "forecast_ledger"
        )
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "SUCCESS",
        "decision_id": payload["decision_id"],
        "path": str(path),
        "execution_submitted": False,
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_close_no_trade_session(args: argparse.Namespace) -> int:
    """Persist an explicit no-trade session closure without inferring executions."""
    from .decision_memory import record_no_trade_session

    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        path = record_no_trade_session(
            settings.data_dir, payload, forecast_root=settings.data_dir / "forecast_ledger"
        )
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "SUCCESS",
        "session_id": payload["session_id"],
        "path": str(path),
        "execution_verification": payload["execution_verification"]["status"],
        "execution_submitted": False,
    }, indent=2, ensure_ascii=False))
    return 0




def cmd_search_decision_memory(args: argparse.Namespace) -> int:
    """Search explicit decisions using exact local relational filters."""
    from .decision_memory import search_decisions

    try:
        result = search_decisions(
            settings.data_dir,
            instrument=args.symbol,
            decision_type=args.decision_type,
            scenario_id=args.scenario_id,
            start_at=args.start_at,
            end_at=args.end_at,
            limit=args.limit,
            forecast_root=settings.data_dir / "forecast_ledger",
        )
    except (ValueError, OSError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    result["status"] = "SUCCESS"
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0


def cmd_search_no_trade_sessions(args: argparse.Namespace) -> int:
    """Search explicit no-trade session closures using exact local filters."""
    from .decision_memory import search_no_trade_sessions

    try:
        result = search_no_trade_sessions(
            settings.data_dir,
            instrument=args.symbol,
            execution_verification=args.execution_verification,
            start_at=args.start_at,
            end_at=args.end_at,
            limit=args.limit,
            forecast_root=settings.data_dir / "forecast_ledger",
        )
    except (ValueError, OSError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    result["status"] = "SUCCESS"
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0



def cmd_search_replay_memory(args: argparse.Namespace) -> int:
    """Retrieve partial replay episodes by exact local filters; no similarity ranking."""
    from .episodic_memory import search_replay_episodes

    settings.ensure_directories()
    try:
        result = search_replay_episodes(
            settings.data_dir / "replays",
            instrument=args.symbol,
            scenario_id=args.scenario_id,
            status=args.status,
            hypothesis=args.hypothesis,
            start_at=args.start_at,
            end_at=args.end_at,
            limit=args.limit,
            decision_root=settings.data_dir,
            forecast_root=settings.data_dir / "forecast_ledger",
        )
    except (ValueError, OSError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    result["status"] = "SUCCESS"
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0



def cmd_forecast_report(args: argparse.Namespace) -> int:
    """Build descriptive forecast/no-trade outcome summaries from the local ledger."""
    from .forecast_analytics import build_forecast_quality_report

    settings.ensure_directories()
    ledger_root = settings.data_dir / "forecast_ledger"
    try:
        report = build_forecast_quality_report(ledger_root)
        if args.output:
            target = Path(args.output).expanduser()
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_suffix(target.suffix + ".tmp")
            temporary.write_text(
                json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            temporary.replace(target)
        else:
            target = None
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({
            "status": "FAILED",
            "error": f"{type(exc).__name__}: {exc}",
        }, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    result = dict(report)
    result["status"] = "SUCCESS"
    result["output_file"] = str(target) if target else None
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0




def cmd_risk_baseline(args: argparse.Namespace) -> int:
    """Explicit baseline operations; never auto-reset or authorize trading."""
    from .risk_baseline_store import RiskBaselineStore
    store = RiskBaselineStore(args.database)
    if args.operation in ("initialize", "observe") and (args.equity is None or args.observed_at is None):
        raise ValueError("initialize/observe require --equity and --observed-at")
    if args.operation == "initialize":
        observed = datetime.fromisoformat(args.observed_at.replace("Z", "+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        baseline = store.initialize_session(account_scope=args.account_scope,
            session_date_utc=args.session_date, equity=args.equity, observed_at=observed)
    elif args.operation == "observe":
        observed = datetime.fromisoformat(args.observed_at.replace("Z", "+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        baseline = store.observe_equity(account_scope=args.account_scope,
            session_date_utc=args.session_date, equity=args.equity, observed_at=observed)
    else:
        baseline = store.get(account_scope=args.account_scope, session_date_utc=args.session_date)
    if baseline is None:
        print(json.dumps({"status":"INSUFFICIENT_DATA","reason":"BASELINE_MISSING"},indent=2))
        return 2
    report={"status":"AVAILABLE","account_scope":baseline.account_scope,
        "session_date_utc":baseline.session_date_utc,
        "session_start_equity":str(baseline.session_start_equity),
        "peak_equity":str(baseline.peak_equity),"updated_at":baseline.updated_at,
        "version":baseline.version,"trading_authorized":False}
    print(json.dumps(report,indent=2,sort_keys=True))
    return 0




def cmd_evaluate_persisted_baseline(args: argparse.Namespace) -> int:
    from .risk_baseline_store import RiskBaselineStore
    from .risk_baseline_evaluation import evaluate_with_persisted_baseline
    store=RiskBaselineStore(args.database)
    baseline=store.get(account_scope=args.account_scope,session_date_utc=args.session_date)
    result=evaluate_with_persisted_baseline(baseline=baseline,account_scope=args.account_scope,
        session_date_utc=args.session_date,current_equity=args.current_equity,
        max_daily_loss_fraction=args.max_daily_loss_fraction,
        max_drawdown_fraction=args.max_drawdown_fraction)
    report={"status":result.status,"reason":result.reason,
        "baseline_version":result.baseline_version,"trading_authorized":False,
        "result":None if result.result is None else result.result.__dict__}
    print(json.dumps(report,indent=2,sort_keys=True,default=str))
    return 0 if result.status=="WITHIN_LIMIT" else 2




def cmd_unified_review(args):
    from .unified_intelligence_review_pipeline import run_review_bundle_file
    try:
        result=run_review_bundle_file(args.bundle,args.report_root)
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
        return 0 if result["report"]["status"]=="REVIEW_ONLY" else 2
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2),file=sys.stderr)
        return 1

def cmd_checkpoint_audit(args):
    from .recovery_checkpoint_audit import audit_recovery_checkpoints
    try:
        paths=json.loads(Path(args.paths).read_text(encoding="utf-8"))
        if not isinstance(paths,list):raise ValueError("paths file must contain JSON array")
        report=audit_recovery_checkpoints(state_paths=paths)
        output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
        if args.output:
            target=Path(args.output);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(output+"\\n",encoding="utf-8")
        print(output);return 0 if report["status"]=="PASS" else 2
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2),file=sys.stderr);return 1

def cmd_local_validation(args: argparse.Namespace) -> int:
    from .local_validation import run
    return run()


def cmd_pdf_corpus_audit(args: argparse.Namespace) -> int:
    """Verify the integrity and extraction coverage of a local PDF manifest."""
    from .pdf_corpus_coverage_audit import audit_pdf_manifest
    report = audit_pdf_manifest(args.manifest, expected_documents=args.expected_documents)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        report["output_path"] = str(target)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        temporary.replace(target)
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if report.get("status") in {"COVERAGE_REPORTED", "INCOMPLETE"} else 2


def cmd_runtime_shadow_cycle(args: argparse.Namespace) -> int:
    """Delegate to the canonical read-only runner with explicit local snapshots."""
    from .runtime_shadow_runner_cli import main as shadow_runner_main
    argv=["--symbol",args.symbol,"--timeframes",args.timeframes]
    for flag,name in (
        ("--as-of","as_of"),("--market-data-root","market_data_root"),("--output","output"),
        ("--event-calendar-json","event_calendar_json"),("--event-price-rows-json","event_price_rows_json"),
        ("--portfolio-snapshot-json","portfolio_snapshot_json"),("--portfolio-stress-json","portfolio_stress_json"),
        ("--candidate-risk-inputs-json","candidate_risk_inputs_json"),("--methodology-evidence-json","methodology_evidence_json"),
        ("--forecast-templates-json","forecast_templates_json"),
    ):
        value=getattr(args,name,None)
        if value:
            argv.extend([flag,str(value)])
    if getattr(args,"invoke_local_model",False):
        argv.append("--invoke-local-model")
    if getattr(args,"local_model",None):
        argv.extend(["--local-model",str(args.local_model)])
    if getattr(args,"local_reasoner_endpoint",None):
        argv.extend(["--local-reasoner-endpoint",str(args.local_reasoner_endpoint)])
    if getattr(args,"local_reasoner_timeout_seconds",None) is not None:
        argv.extend(["--local-reasoner-timeout-seconds",str(args.local_reasoner_timeout_seconds)])
    return shadow_runner_main(argv)


def cmd_multi_symbol_shadow_batch(args: argparse.Namespace) -> int:
    """Run isolated review-only cycles for a configured symbol batch."""
    from .multi_symbol_shadow_batch import run_batch, persist_batch
    try:
        settings.ensure_directories()
        symbols=[item.strip() for item in args.symbols.split(",") if item.strip()]
        timeframes=[item.strip() for item in args.timeframes.split(",") if item.strip()]
        if args.resume and (not args.checkpoint or not args.as_of):
            raise ValueError("--resume requires both --checkpoint and an explicit --as-of cutoff")
        if args.invoke_local_model and not (isinstance(args.local_model,str) and args.local_model.strip()):
            raise ValueError("--invoke-local-model requires --local-model")
        if args.invoke_local_model:
            if (isinstance(args.local_reasoner_timeout_seconds,bool)
                    or not math.isfinite(args.local_reasoner_timeout_seconds)
                    or args.local_reasoner_timeout_seconds<=0):
                raise ValueError("local reasoner timeout must be finite and positive")
            from .ollama_reasoner_adapter import _validate_loopback_endpoint
            _validate_loopback_endpoint(args.local_reasoner_endpoint)
        if args.preflight_only:
            from .batch_data_preflight import inspect_batch_data
            report=inspect_batch_data(symbols=symbols,timeframes=timeframes,market_data_root=(Path(args.market_data_root).expanduser() if args.market_data_root else settings.market_data_dir/"ohlc"),deep_scan=args.deep_scan)
            print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False))
            return 0 if report["incomplete_symbols"]==0 else 2
        from .runtime_shadow_cycle import run_runtime_shadow_cycle
        data_root=Path(args.market_data_root).expanduser() if args.market_data_root else settings.market_data_dir/"ohlc"
        reasoner_endpoint=args.local_reasoner_endpoint
        reasoner_timeout=args.local_reasoner_timeout_seconds
        def symbol_runner(*,symbol,timeframes,as_of,**kwargs):
            safe_symbol="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in symbol)
            return run_runtime_shadow_cycle(symbol=symbol,timeframes=timeframes,as_of=as_of,
                market_data_root=data_root/safe_symbol,invoke_local_model=args.invoke_local_model,
                local_model=args.local_model,local_reasoner_endpoint=reasoner_endpoint,
                local_reasoner_timeout_seconds=reasoner_timeout)
        target_dir=Path(args.output).expanduser() if args.output else settings.data_dir/"runtime_shadow_batch"
        portfolio_risk_inputs=_load_portfolio_risk_review_inputs(args.portfolio_risk_input_json)
        lock=nullcontext()
        if args.checkpoint:
            from .pipeline_run_lock import run_lock
            lock=run_lock(str(Path(args.checkpoint).expanduser())+".run.lock")
        incident_summary={"status":"NOT_CONFIGURED","active_count":0}
        with lock:
            batch=run_batch(symbols=symbols,cycle_runner=symbol_runner,timeframes=timeframes,as_of=args.as_of,
                checkpoint_path=args.checkpoint,resume_from=args.checkpoint if args.resume else None,
                request_metadata={"market_data_root":str(data_root.resolve()),"local_reasoner":{
                    "enabled":bool(args.invoke_local_model),"model":args.local_model if args.invoke_local_model else None,
                    "endpoint":reasoner_endpoint if args.invoke_local_model else None,
                    "timeout_seconds":reasoner_timeout if args.invoke_local_model else None}})
            from .runtime_multi_asset_bridge import attach_batch_multi_asset_review
            batch=attach_batch_multi_asset_review(batch,as_of=batch["as_of"],timeframe=args.cross_asset_timeframe,
                min_observations=args.min_correlation_observations,
                portfolio_risk_review_inputs=portfolio_risk_inputs)
            persisted=persist_batch(batch,target_dir)
        if args.incident_ledger:
            from .runtime_incident_ledger import reconcile_shadow_batch_incidents
            incident_summary=reconcile_shadow_batch_incidents(Path(args.incident_ledger).expanduser(),batch)
        print(json.dumps({"status":"COMPLETED","batch_hash":batch["batch_hash"],"summary":batch["summary"],"cross_asset_review_status":batch["multi_asset_review"]["status"],"cross_asset_candidates":batch["multi_asset_review"]["candidate_count"],"portfolio_risk_admission_status":batch["multi_asset_review"]["portfolio_risk_admission"]["status"],"incident_summary":incident_summary,"output_path":str(persisted),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2,ensure_ascii=False))
        return 0 if batch["summary"]["failed"]==0 else 2
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2,ensure_ascii=False),file=sys.stderr)
        return 1


def cmd_runtime_incidents(args: argparse.Namespace) -> int:
    from .runtime_incident_ledger import audit_runtime_incidents
    try:
        report=audit_runtime_incidents(Path(args.ledger_dir).expanduser())
        print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False))
        return 0
    except (ValueError,OSError) as exc:
        print(json.dumps({"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}",
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2),file=sys.stderr)
        return 2


def cmd_runtime_scheduler(args: argparse.Namespace) -> int:
    from .runtime_shadow_scheduler import run_periodic_shadow_scheduler
    import subprocess
    try:
        root=Path(args.state_dir).expanduser().resolve()
        if args.refresh_macro:
            if (isinstance(args.macro_refresh_interval_seconds,bool)
                    or not math.isfinite(args.macro_refresh_interval_seconds)
                    or args.macro_refresh_interval_seconds<300):
                raise ValueError("macro refresh interval must be finite and at least 300 seconds")
            if (isinstance(args.macro_refresh_retry_seconds,bool)
                    or not math.isfinite(args.macro_refresh_retry_seconds)
                    or args.macro_refresh_retry_seconds<300):
                raise ValueError("macro refresh retry interval must be finite and at least 300 seconds")
            if isinstance(args.macro_lookback_years,bool) or not 1<=args.macro_lookback_years<=10:
                raise ValueError("macro lookback years must be between 1 and 10")
        if args.invoke_local_model and not (isinstance(args.local_model,str) and args.local_model.strip()):
            raise ValueError("--invoke-local-model requires --local-model")
        if args.invoke_local_model:
            if (isinstance(args.local_reasoner_timeout_seconds,bool)
                    or not math.isfinite(args.local_reasoner_timeout_seconds)
                    or args.local_reasoner_timeout_seconds<=0):
                raise ValueError("local reasoner timeout must be finite and positive")
            from .ollama_reasoner_adapter import _validate_loopback_endpoint
            _validate_loopback_endpoint(args.local_reasoner_endpoint)
        cycle_contexts={}
        def refresh_macro_sources():
            from .macro_source_refresh import macro_refresh_due,record_macro_refresh_attempt
            from .pipeline_run_lock import run_lock
            macro_root=settings.data_dir/"macro"
            with run_lock(str(macro_root/"scheduled_source_refresh.lock")):
                now=datetime.now(timezone.utc)
                refresh_profile={"schema_version":"structured-macro-refresh-profile/1",
                    "bls_lookback_years":args.macro_lookback_years,
                    "sources":["BLS_API_CPI_PAYROLL","TREASURY_NOMINAL","TREASURY_REAL",
                        "CFTC_GOLD_DISAGGREGATED_FUTURES_ONLY","CFTC_NASDAQ_TFF_FUTURES_ONLY",
                        "BEA_OFFICIAL_RELEASE_SCHEDULE"]}
                due,previous=macro_refresh_due(macro_root,as_of=now.isoformat(),
                    interval_seconds=args.macro_refresh_interval_seconds,
                    retry_seconds=args.macro_refresh_retry_seconds,profile=refresh_profile)
                if not due:
                    return ({"status":"SKIPPED_FRESH","last_attempted_at":previous["last_attempted_at"],
                        "refresh_interval_seconds":args.macro_refresh_interval_seconds,"state_hash":previous["state_hash"]},True)
                year=now.year
                start_year=year-args.macro_lookback_years+1
                base=[sys.executable,"-m","market_intelligence"]
                source_status={}
                previous_sources=(previous.get("source_status",{}) if isinstance(previous,dict)
                    and previous.get("profile")==refresh_profile
                    and previous.get("status")=="PARTIAL" else {})
                macro_inputs_refreshed=False
                commands=[
                    ("bls_series",base+["sync-bls-series","--start-year",str(start_year),"--end-year",str(year),"--source-verified"],"SUCCESS",("observations_written",)),
                    ("treasury_nominal",base+["sync-treasury-rates","--year",str(year),"--curve","nominal","--source-verified"],"SUCCESS",("observations_written",)),
                    ("treasury_real",base+["sync-treasury-rates","--year",str(year),"--curve","real","--source-verified"],"SUCCESS",("observations_written",)),
                    ("cftc_gold",base+["sync-cftc-cot","--report","GOLD","--source-verified"],"SUCCESS",("row_count",)),
                    ("cftc_nasdaq",base+["sync-cftc-cot","--report","NASDAQ","--source-verified"],"SUCCESS",("row_count",)),
                    ("bea_release_calendar",base+["sync-bea-release-calendar","--source-verified"],"SUCCESS",("events_written",)),
                ]
                for label,command,expected_status,count_fields in commands:
                    cached=previous_sources.get(label) if isinstance(previous_sources,dict) else None
                    if isinstance(cached,dict) and cached.get("status")==expected_status:
                        source_status[label]={**cached,"reused_from_previous_attempt":True}
                        continue
                    try:
                        result=subprocess.run(command,capture_output=True,text=True,check=False)
                        payload=json.loads(result.stdout)
                        status=payload.get("status") if isinstance(payload,dict) else None
                        row={"status":status if isinstance(status,str) else "INVALID_REPORT"}
                        for field in count_fields:
                            if isinstance(payload,dict) and isinstance(payload.get(field),int):
                                row[field]=payload[field]
                        if result.returncode!=0 or status!=expected_status:
                            row["status"]="FAILED"
                        source_status[label]=row
                        if label in {"bls_series","treasury_nominal","treasury_real","bea_release_calendar"} and row["status"]==expected_status:
                            macro_inputs_refreshed=True
                    except (OSError,ValueError,json.JSONDecodeError) as exc:
                        source_status[label]={"status":"FAILED","error_type":type(exc).__name__}
                cached_context=previous_sources.get("macro_context") if isinstance(previous_sources,dict) else None
                if (not macro_inputs_refreshed and isinstance(cached_context,dict)
                        and cached_context.get("status")=="AVAILABLE"):
                    source_status["macro_context"]={**cached_context,"reused_from_previous_attempt":True}
                else:
                    try:
                        result=subprocess.run(base+["analyze-macro"],capture_output=True,text=True,check=False)
                        payload=json.loads(result.stdout)
                        status=payload.get("status") if isinstance(payload,dict) else None
                        row={"status":status if isinstance(status,str) else "INVALID_REPORT"}
                        for field in ("source_observation_count","feature_count","macro_evidence_graph_nodes"):
                            if isinstance(payload,dict) and isinstance(payload.get(field),int):
                                row[field]=payload[field]
                        if result.returncode!=0 or status!="AVAILABLE": row["status"]="FAILED"
                        source_status["macro_context"]=row
                    except (OSError,ValueError,json.JSONDecodeError) as exc:
                        source_status["macro_context"]={"status":"FAILED","error_type":type(exc).__name__}
                expected={"bls_series":"SUCCESS","treasury_nominal":"SUCCESS",
                    "treasury_real":"SUCCESS","cftc_gold":"SUCCESS",
                    "cftc_nasdaq":"SUCCESS","bea_release_calendar":"SUCCESS",
                    "macro_context":"AVAILABLE"}
                complete=all(source_status.get(label,{}).get("status")==status
                    for label,status in expected.items())
                state=record_macro_refresh_attempt(macro_root,
                    attempted_at=datetime.now(timezone.utc).isoformat(),source_status=source_status,
                    status="COMPLETED" if complete else "PARTIAL",profile=refresh_profile)
                return ({"status":"COMPLETED" if complete else "PARTIAL",
                    "attempted_at":state["last_attempted_at"],"lookback_years":args.macro_lookback_years,
                    "refresh_interval_seconds":args.macro_refresh_interval_seconds,"sources":source_status,
                    "state_hash":state["state_hash"]},complete)

        def prepare_cycle(cycle_id, resume, prior_context):
            if resume:
                context=prior_context if isinstance(prior_context,dict) else {
                    "source_sync":{"status":"UNKNOWN","reason_code":"RESUME_CONTEXT_MISSING"}}
                cycle_contexts[cycle_id]=context
                return context
            source_sync={}
            components=[]
            if args.news_feed_config_json:
                config_path=Path(args.news_feed_config_json).expanduser()
                ingest_command=[sys.executable,"-m","market_intelligence","news-rss-ingest",
                    "--feed-config-json",str(config_path),"--output-dir",str(settings.data_dir/"news_feeds")]
                try:
                    config_hash=hashlib.sha256(config_path.read_bytes()).hexdigest()
                    ingest_result=subprocess.run(ingest_command,capture_output=True,text=True,check=False)
                    if hashlib.sha256(config_path.read_bytes()).hexdigest()!=config_hash:
                        raise ValueError("news feed configuration changed during ingestion")
                    ingest_payload=json.loads(ingest_result.stdout)
                    feed_results=ingest_payload.get("feeds") if isinstance(ingest_payload,dict) else None
                    if not isinstance(feed_results,list) or not feed_results:
                        raise ValueError("news ingestion report has no configured feed results")
                    news_status=ingest_payload.get("status")
                    source_sync.update({"feed_count":len(feed_results),"feed_config_sha256":config_hash,
                        "persisted_feed_ids":sorted(item["feed_id"] for item in feed_results
                            if isinstance(item,dict) and item.get("status")=="SNAPSHOT_PERSISTED"),
                        "failed_feed_ids":sorted(item["feed_id"] for item in feed_results
                            if isinstance(item,dict) and item.get("status")=="FAILED"),
                        "raw_payload_sha256":sorted(item["raw_payload_sha256"] for item in feed_results
                            if isinstance(item,dict) and item.get("status")=="SNAPSHOT_PERSISTED"
                            and isinstance(item.get("raw_payload_sha256"),str))})
                    if ingest_result.returncode!=0 or news_status!="COMPLETED":
                        if news_status=="COMPLETED": news_status="PARTIAL"
                        source_sync["news_status"]=news_status
                        components.append(False)
                    else:
                        source_sync["news_status"]="COMPLETED"
                        components.append(True)
                except (OSError,ValueError,json.JSONDecodeError) as exc:
                    source_sync.update({"news_status":"FAILED","reason_code":"NEWS_INGESTION_UNAVAILABLE",
                        "news_error_type":type(exc).__name__})
                    components.append(False)

            if args.refresh_macro:
                macro_report,macro_complete=refresh_macro_sources()
                source_sync["macro_refresh"]=macro_report
                components.append(macro_complete)

            if components:
                source_sync["status"]="COMPLETED" if all(components) else "PARTIAL"
                if not all(components):
                    source_sync["reason_code"]=("MACRO_SOURCE_SYNC_INCOMPLETE" if
                        source_sync.get("macro_refresh",{}).get("status")=="PARTIAL"
                        else "NEWS_INGESTION_INCOMPLETE")
                context={"source_sync":source_sync}
            else:
                context={}
            cycle_contexts[cycle_id]=context
            return context

        def run_cycle(cycle_id, cutoff, resume):
            cycle_root=root/"cycles"/cycle_id
            checkpoint=cycle_root/"checkpoint.json"
            cycle_context=cycle_contexts.get(cycle_id,{})
            source_sync=cycle_context.get("source_sync")
            command=[sys.executable,"-m","market_intelligence","runtime-shadow-batch",
                "--symbols",args.symbols,"--timeframes",args.timeframes,"--as-of",cutoff,
                "--checkpoint",str(checkpoint),"--incident-ledger",str(root/"incidents"),
                "--output",str(root/"reports")]
            if args.market_data_root:
                command.extend(["--market-data-root",str(Path(args.market_data_root).expanduser())])
            if args.invoke_local_model:
                command.append("--invoke-local-model")
                command.extend(["--local-model",args.local_model,
                    "--local-reasoner-endpoint",args.local_reasoner_endpoint,
                    "--local-reasoner-timeout-seconds",str(args.local_reasoner_timeout_seconds)])
            if resume and checkpoint.exists(): command.append("--resume")
            result=subprocess.run(command,capture_output=True,text=True,check=False)
            try:
                payload=json.loads(result.stdout)
            except json.JSONDecodeError as exc:
                raise RuntimeError("shadow batch returned invalid JSON: "+result.stderr[-500:]) from exc
            if result.returncode not in {0,2}:
                raise RuntimeError(str(payload.get("error") or result.stderr[-500:]))
            source_sync_incomplete=source_sync is not None and source_sync.get("status")!="COMPLETED"
            return {"status":"COMPLETED" if result.returncode==0 and not source_sync_incomplete else "COMPLETED_WITH_FAILURES",
                "batch_hash":payload.get("batch_hash"),"failed":payload.get("summary",{}).get("failed",0),
                **({"source_sync":source_sync} if source_sync is not None else {}),
                **({"reason_code":source_sync.get("reason_code","SOURCE_SYNC_INCOMPLETE")}
                    if source_sync_incomplete else {})}
        report=run_periodic_shadow_scheduler(run_cycle=run_cycle,prepare_cycle=prepare_cycle,state_dir=root,
            interval_seconds=args.interval_seconds,max_cycles=args.max_cycles)
        print(json.dumps(report,indent=2,ensure_ascii=False))
        return 0 if report["cycles_failed"]==0 else 2
    except (ValueError,OSError,RuntimeError) as exc:
        print(json.dumps({"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}",
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2),file=sys.stderr)
        return 2


def cmd_runtime_scheduler_audit(args: argparse.Namespace) -> int:
    from .runtime_shadow_scheduler import audit_shadow_scheduler
    try:
        print(json.dumps(audit_shadow_scheduler(Path(args.state_dir).expanduser()),indent=2,ensure_ascii=False))
        return 0
    except (ValueError,OSError) as exc:
        print(json.dumps({"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}",
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2),file=sys.stderr)
        return 2


def cmd_news_rss_ingest(args: argparse.Namespace) -> int:
    from .news_rss_ingestion import fetch_feed, persist_snapshot
    try:
        raw=Path(args.feed_config_json).expanduser().read_text(encoding="utf-8")
        def unique_pairs(pairs):
            value={}
            for key,item in pairs:
                if key in value: raise ValueError("duplicate JSON key: "+key)
                value[key]=item
            return value
        feeds=json.loads(raw,parse_constant=lambda value: (_ for _ in ()).throw(ValueError("invalid JSON constant")),object_pairs_hook=unique_pairs)
        if not isinstance(feeds,list): raise ValueError("feed config must be a JSON array")
        ids=[row.get("feed_id") for row in feeds if isinstance(row,dict)]
        if len(ids)!=len(feeds) or any(not isinstance(value,str) or not value.strip() for value in ids) or len(set(ids))!=len(ids): raise ValueError("feed config contains invalid or duplicate feed IDs")
        results=[]
        for feed in feeds:
            try:
                snapshot=fetch_feed(feed,timeout=args.timeout_seconds)
                path=persist_snapshot(snapshot,args.output_dir)
                results.append({"feed_id":feed["feed_id"],"status":"SNAPSHOT_PERSISTED","record_count":snapshot["record_count"],"raw_payload_sha256":snapshot["raw_payload_sha256"],"path":str(path)})
            except (ValueError,OSError) as exc:
                results.append({"feed_id":feed.get("feed_id"),"status":"FAILED","error":f"{type(exc).__name__}: {exc}"})
        report={"schema_version":"news-feed-ingestion-run/0.1.0","status":"COMPLETED" if all(x["status"]=="SNAPSHOT_PERSISTED" for x in results) else "PARTIAL","feeds":results,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
        print(json.dumps(report,indent=2,ensure_ascii=False))
        return 0 if report["status"]=="COMPLETED" else 2
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2),file=sys.stderr)
        return 2


def cmd_options_snapshot_import(args: argparse.Namespace) -> int:
    from .options_chain_snapshot import validate_options_snapshot,persist_options_snapshot
    try:
        def unique_pairs(pairs):
            value={}
            for key,item in pairs:
                if key in value: raise ValueError("duplicate JSON key: "+key)
                value[key]=item
            return value
        payload=json.loads(Path(args.input_json).expanduser().read_text(encoding="utf-8"),
            parse_constant=lambda value: (_ for _ in ()).throw(ValueError("invalid JSON constant")),object_pairs_hook=unique_pairs)
        snapshot=validate_options_snapshot(payload)
        path=persist_options_snapshot(snapshot,args.output_dir)
        print(json.dumps({"status":"SNAPSHOT_PERSISTED","instrument":snapshot["instrument"],
            "snapshot_hash":snapshot["snapshot_hash"],"positioning_level":snapshot["positioning_level"],
            "dealer_side":snapshot["dealer_side"],"gex_status":snapshot["gex_status"],"path":str(path),
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2,ensure_ascii=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}",
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2),file=sys.stderr)
        return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="miat", description="Market Intelligence & Adaptive Trading — local runtime"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    baseline_eval = sub.add_parser("evaluate-risk-baseline", help="Valuta limiti daily-loss/drawdown su baseline persistente; output NO-ORDER")
    baseline_eval.add_argument("--database", required=True)
    baseline_eval.add_argument("--account-scope", required=True)
    baseline_eval.add_argument("--session-date", required=True)
    baseline_eval.add_argument("--current-equity", required=True)
    baseline_eval.add_argument("--max-daily-loss-fraction", required=True)
    baseline_eval.add_argument("--max-drawdown-fraction", required=True)
    baseline_eval.set_defaults(func=cmd_evaluate_persisted_baseline)

    baseline = sub.add_parser("risk-baseline", help="Gestione esplicita del baseline persistente; nessuna autorizzazione ordini")
    baseline.add_argument("operation", choices=("initialize", "observe", "show"))
    baseline.add_argument("--database", required=True)
    baseline.add_argument("--account-scope", required=True)
    baseline.add_argument("--session-date", required=True, help="UTC date YYYY-MM-DD, supplied explicitly")
    baseline.add_argument("--equity", help="Positive equity; required for initialize/observe")
    baseline.add_argument("--observed-at", help="Timezone-aware ISO-8601 timestamp; required for initialize/observe")
    baseline.set_defaults(func=cmd_risk_baseline)

    local_validate = sub.add_parser("local-validate", help="Esegue verifiche esclusivamente locali: compile, import, pytest, Ruff")
    local_validate.set_defaults(func=cmd_local_validation)

    pdf_audit = sub.add_parser("pdf-corpus-audit", help="Verifica hash e copertura estrazione del manifest PDF locale")
    pdf_audit.add_argument("--manifest", required=True, help="Percorso al manifest.json prodotto dall'ingestion locale")
    pdf_audit.add_argument("--expected-documents", type=int, default=86)
    pdf_audit.add_argument("--output", default=None, help="Salva il report JSON, oltre a stamparlo")
    pdf_audit.set_defaults(func=cmd_pdf_corpus_audit)

    shadow = sub.add_parser("runtime-shadow-cycle", help="Esegue il ciclo multi-timeframe locale read-only/shadow")
    shadow.add_argument("--symbol", required=True)
    shadow.add_argument("--timeframes", default="M15,H1,H4,D1", help="Lista CSV di timeframe")
    shadow.add_argument("--as-of", default=None, help="Cutoff ISO-8601 timezone-aware")
    shadow.add_argument("--market-data-root", default=None, help="Override directory OHLC Parquet")
    shadow.add_argument("--output", default=None, help="Salva copia del report JSON")
    shadow.add_argument("--event-calendar-json", default=None, help="Envelope verificato con source, source_as_of, max_source_age_seconds, complete ed events")
    shadow.add_argument("--event-price-rows-json", default=None, help="Prezzi OHLC per lo studio eventi")
    shadow.add_argument("--portfolio-snapshot-json", default=None, help="Snapshot con observed_at, max_age_seconds, account_equity, positions e limits")
    shadow.add_argument("--portfolio-stress-json", default=None, help="Snapshot con observed_at, max_age_seconds, exposures e scenarios")
    shadow.add_argument("--candidate-risk-inputs-json", default=None, help="Bundle di input per il Risk Engine deterministico")
    shadow.add_argument("--methodology-evidence-json", default=None, help="Evidence metodologiche source-backed")
    shadow.add_argument("--forecast-templates-json", default=None, help="Template forecast congelati con outcome misurabile e orizzonte esplicito")
    shadow.add_argument("--invoke-local-model", action="store_true", help="Invoca Ollama locale; output consultivo e non autorizzante")
    shadow.add_argument("--local-model", default=None, help="Tag del modello Ollama già installato localmente")
    shadow.add_argument("--local-reasoner-endpoint", default=None, help="Endpoint loopback Ollama")
    shadow.add_argument("--local-reasoner-timeout-seconds", type=float, default=None, help="Timeout chiamata locale")
    shadow.set_defaults(func=cmd_runtime_shadow_cycle)
    shadow_batch = sub.add_parser("runtime-shadow-batch", help="Cicli review-only isolati per più simboli")
    shadow_batch.add_argument("--symbols", required=True, help="Lista CSV simboli")
    shadow_batch.add_argument("--timeframes", default="M15,H1,H4,D1")
    shadow_batch.add_argument("--as-of", default=None, help="Cutoff ISO-8601 timezone-aware")
    shadow_batch.add_argument("--market-data-root", default=None, help="Override directory OHLC per-symbol; usarlo solo per fixture singolo simbolo")
    shadow_batch.add_argument("--invoke-local-model",action="store_true",help="Invoca il modello Ollama locale per ogni strumento; output consultivo e non autorizzante")
    shadow_batch.add_argument("--local-model",default=None,help="Tag Ollama locale richiesto con --invoke-local-model")
    shadow_batch.add_argument("--local-reasoner-endpoint",default="http://127.0.0.1:11434/api/generate")
    shadow_batch.add_argument("--local-reasoner-timeout-seconds",type=float,default=180)
    shadow_batch.add_argument("--output", default=None, help="Directory destinazione opzionale per report content-addressed")
    shadow_batch.add_argument("--preflight-only", action="store_true", help="Controlla partizioni Parquet senza eseguire cicli")
    shadow_batch.add_argument("--deep-scan", action="store_true", help="Legge e valida payload Parquet (solo preflight)")
    shadow_batch.add_argument("--cross-asset-timeframe", default="H1", help="Timeframe comune per il cross-asset return review; richiede dati di quel timeframe")
    shadow_batch.add_argument("--min-correlation-observations", type=int, default=30, help="Numero minimo di return comuni per correlazione; almeno 2")
    shadow_batch.add_argument("--checkpoint", default=None, help="File checkpoint atomico aggiornato dopo ogni simbolo")
    shadow_batch.add_argument("--resume", action="store_true", help="Riprende solo un checkpoint hash-valid con stesso cutoff, simboli e timeframe; richiede --as-of")
    shadow_batch.add_argument("--portfolio-risk-input-json", default=None, help="Envelope cutoff-bound con risk_inputs e opzionale portfolio_contract_inputs per shortlist/budget portfolio")
    shadow_batch.add_argument("--incident-ledger", default=None, help="Ledger append-only opzionale per aprire gli incidenti dei cicli falliti e chiuderli dopo un retry riuscito")
    shadow_batch.set_defaults(func=cmd_multi_symbol_shadow_batch)
    runtime_incidents=sub.add_parser("runtime-incidents",help="Verifica il ledger append-only degli incidenti shadow")
    runtime_incidents.add_argument("operation",choices=("verify",))
    runtime_incidents.add_argument("--ledger-dir",required=True)
    runtime_incidents.set_defaults(func=cmd_runtime_incidents)
    runtime_scheduler=sub.add_parser("runtime-scheduler",help="Esegue cicli shadow periodici con recovery e alert locali")
    scheduler_ops=runtime_scheduler.add_subparsers(dest="operation",required=True)
    scheduler_run=scheduler_ops.add_parser("run",help="Avvia il supervisor review-only")
    scheduler_run.add_argument("--symbols",required=True)
    scheduler_run.add_argument("--timeframes",default="M15,H1,H4,D1")
    scheduler_run.add_argument("--interval-seconds",type=float,required=True)
    scheduler_run.add_argument("--max-cycles",type=int,default=None,help="Limite opzionale per run controllati")
    scheduler_run.add_argument("--state-dir",required=True)
    scheduler_run.add_argument("--market-data-root",default=None,
        help="Root contenente le cartelle OHLC per simbolo; può essere la root restituita dall'import CSV")
    scheduler_run.add_argument("--news-feed-config-json",default=None,
        help="Opt-in: aggiorna feed RSS/Atom HTTPS configurati prima dei cicli; feed incompleti falliscono il ciclo")
    scheduler_run.add_argument("--refresh-macro",action="store_true",
        help="Opt-in: acquisisce BLS, Treasury e CFTC COT allowlisted a intervalli e ricostruisce il contesto macro; esclude il calendario HTML")
    scheduler_run.add_argument("--macro-refresh-interval-seconds",type=float,default=86400,
        help="Intervallo minimo fra tentativi di refresh macro; minimo 300 secondi")
    scheduler_run.add_argument("--macro-refresh-retry-seconds",type=float,default=900,
        help="Intervallo prima di riprovare un refresh macro incompleto; minimo 300 secondi")
    scheduler_run.add_argument("--macro-lookback-years",type=int,default=5,
        help="Anni BLS da richiedere per CPI/payroll; da 1 a 10")
    scheduler_run.add_argument("--invoke-local-model",action="store_true",
        help="Opt-in: invoca Ollama locale per ogni strumento del ciclo review-only")
    scheduler_run.add_argument("--local-model",default=None,help="Tag del modello Ollama locale richiesto con --invoke-local-model")
    scheduler_run.add_argument("--local-reasoner-endpoint",default="http://127.0.0.1:11434/api/generate")
    scheduler_run.add_argument("--local-reasoner-timeout-seconds",type=float,default=180)
    scheduler_run.set_defaults(func=cmd_runtime_scheduler)
    scheduler_audit=scheduler_ops.add_parser("verify",help="Verifica il journal append-only del supervisor")
    scheduler_audit.add_argument("--state-dir",required=True)
    scheduler_audit.set_defaults(func=cmd_runtime_scheduler_audit)
    news_ingest=sub.add_parser("news-rss-ingest",help="Acquisisce feed RSS/Atom HTTPS in snapshot immutabili, senza interpretazione automatica")
    news_ingest.add_argument("--feed-config-json",required=True,help="Array locale di feed_id, publisher e URL HTTPS")
    news_ingest.add_argument("--output-dir",required=True)
    news_ingest.add_argument("--timeout-seconds",type=float,default=10)
    news_ingest.set_defaults(func=cmd_news_rss_ingest)
    options_import=sub.add_parser("options-snapshot-import",help="Importa una chain options provider-supplied; dealer side/GEX restano non osservati")
    options_import.add_argument("--input-json",required=True)
    options_import.add_argument("--output-dir",default=str(settings.data_dir/"options"))
    options_import.set_defaults(func=cmd_options_snapshot_import)

    status = sub.add_parser("status", help="Inizializza lo storage locale e mostra lo stato")
    status.set_defaults(func=cmd_status)
    mt5 = sub.add_parser("mt5-check", help="Verifica la connessione read-only a MetaTrader 5")
    mt5.set_defaults(func=cmd_mt5_check)
    import_candles = sub.add_parser(
        "import-candles-csv",
        help="Importa barre CSV fornite dall'operatore in un archivio immutabile e separato per dataset",
    )
    import_candles.add_argument("--input", required=True)
    import_candles.add_argument("--symbol", required=True)
    import_candles.add_argument("--timeframe", required=True)
    import_candles.add_argument("--source-id", required=True, help="Identificativo stabile della fonte dichiarata")
    import_candles.add_argument("--provider", required=True, help="Nome del provider/exporter dichiarato")
    import_candles.add_argument("--timestamp-timezone", default=None, help="Fuso IANA richiesto se i timestamp CSV sono naive")
    import_candles.add_argument("--timestamps-are-bar-open", action="store_true", help="Conferma che i timestamp indicano l'apertura candela")
    import_candles.add_argument(
        "--volume-semantics", choices=("UNKNOWN", "TICK_VOLUME", "EXCHANGE_VOLUME", "REAL_VOLUME"),
        default="UNKNOWN", help="Volume entra nelle feature tick-volume solo se dichiarato TICK_VOLUME",
    )
    import_candles.add_argument("--archive-root", default=None, help="Root isolata dataset; default data/market_imports")
    import_candles.set_defaults(func=cmd_import_candles_csv)
    sync = sub.add_parser("sync-candles", help="Scarica OHLC chiuse da MT5, valida e archivia")
    sync.add_argument("--symbol", required=True)
    sync.add_argument("--timeframe", default="M15")
    sync.add_argument("--bars", type=int, default=1000)
    sync.set_defaults(func=cmd_sync)
    analyze = sub.add_parser("analyze-features", help="Calcola feature, struttura e livelli precedenti")
    analyze.add_argument("--symbol", required=True)
    analyze.add_argument("--timeframe", default="M15")
    analyze.add_argument("--bars", type=int, default=0, help="Ultime N barre; 0 usa tutto lo storico")
    analyze.add_argument("--swing-left", type=int, default=2)
    analyze.add_argument("--swing-right", type=int, default=2)
    analyze.add_argument("--atr-period", type=int, default=14)
    analyze.add_argument("--volatility-period", type=int, default=20)
    analyze.add_argument("--regime-efficiency-period", type=int, default=20)
    analyze.add_argument("--regime-baseline-period", type=int, default=50)
    analyze.add_argument("--tick-size", type=float, default=None, help="Tick size esatto dello strumento, se noto")
    analyze.add_argument("--liquidity-tolerance-ticks", type=float, default=2.0)
    analyze.add_argument("--liquidity-tolerance-atr", type=float, default=0.05)
    analyze.add_argument("--sessions-config", default=None, help="JSON con timezone/start/end per sessione")
    analyze.add_argument("--profile-config", default=None, help="JSON esplicito per il profilo proxy da volume OHLC; richiede --sessions-config")
    analyze.add_argument("--tpo-config", default=None, help="JSON per TPO proxy da range OHLC e bracket temporali; richiede --sessions-config")
    analyze.add_argument("--initial-balance-config", default=None, help="JSON per livelli Initial Balance; richiede --sessions-config e timeframe barra esplicito")
    analyze.add_argument("--scenarios-config", default=None, help="JSON con scenari e condizioni esplicite")
    analyze.add_argument("--methodologies-config", default=None, help="JSON con regole metodologiche source-backed e predicati espliciti")
    analyze.set_defaults(func=cmd_analyze_features)
    analyze_mtf = sub.add_parser("analyze-mtf", help="Unifica contesto ed evidenze su più timeframe")
    analyze_mtf.add_argument("--symbol", required=True)
    analyze_mtf.add_argument("--timeframes", default="D1,H4,H1,M15")
    analyze_mtf.add_argument("--as-of", default=None, help="Cutoff ISO-8601; default UTC now")
    analyze_mtf.add_argument("--history-days", type=int, default=90, help="Calendar-day lookback for historical context")
    analyze_mtf.add_argument("--history-timezone", default="UTC", help="IANA timezone for calendar aggregation; not a broker session calendar")
    analyze_mtf.add_argument("--scenarios-config", default=None, help="JSON con scenari multi-timeframe e condizioni esplicite")
    analyze_mtf.add_argument("--methodologies-config", default=None, help="JSON con regole metodologiche source-backed multi-timeframe")
    analyze_mtf.add_argument("--record-forecast-ledger", action="store_true", help="Congela forecast/no-trade usando evaluation esplicite; solo analisi con cutoff corrente")
    analyze_mtf.set_defaults(func=cmd_analyze_mtf)
    forecast_report = sub.add_parser(
        "forecast-report", help="Report descrittivo degli outcome forecast/no-trade, senza metriche P&L"
    )
    forecast_report.add_argument("--output", default=None, help="Percorso JSON opzionale per il report")
    forecast_report.set_defaults(func=cmd_forecast_report)
    replay_scenarios = sub.add_parser(
        "replay-scenarios", help="Replay causale di scenari su archivi locali point-in-time"
    )
    replay_scenarios.add_argument("--symbol", required=True)
    replay_scenarios.add_argument("--timeframes", default="D1,H4,H1,M15")
    replay_scenarios.add_argument("--start-at", required=True, help="Inizio ISO-8601 timezone-aware")
    replay_scenarios.add_argument("--end-at", required=True, help="Fine ISO-8601 timezone-aware")
    replay_scenarios.add_argument("--clock-timeframe", default="M15")
    replay_scenarios.add_argument("--step-bars", type=int, default=1)
    replay_scenarios.add_argument("--max-snapshots", type=int, default=2000)
    replay_scenarios.add_argument("--scenarios-config", required=True)
    replay_scenarios.set_defaults(func=cmd_replay_scenarios)
    search_memory = sub.add_parser(
        "search-replay-memory",
        help="Recupera episodi storici di replay con filtri esatti locali",
    )
    search_memory.add_argument("--symbol", required=True)
    search_memory.add_argument("--scenario-id", default=None)
    search_memory.add_argument("--status", default=None)
    search_memory.add_argument("--hypothesis", choices=("BULLISH", "BEARISH", "NEUTRAL"), default=None)
    search_memory.add_argument("--start-at", default=None, help="Cutoff iniziale ISO-8601 timezone-aware")
    search_memory.add_argument("--end-at", default=None, help="Cutoff finale ISO-8601 timezone-aware")
    search_memory.add_argument("--limit", type=int, default=50)
    search_memory.set_defaults(func=cmd_search_replay_memory)
    record_decision_parser = sub.add_parser(
        "record-decision",
        help="Registra una decisione esplicita da un file JSON locale",
    )
    record_decision_parser.add_argument("--input", required=True)
    record_decision_parser.set_defaults(func=cmd_record_decision)

    close_no_trade_parser = sub.add_parser(
        "close-no-trade-session",
        help="Registra la chiusura esplicita di una sessione senza operazioni",
    )
    close_no_trade_parser.add_argument("--input", required=True)
    close_no_trade_parser.set_defaults(func=cmd_close_no_trade_session)
    search_decisions = sub.add_parser(
        "search-decision-memory",
        help="Cerca decisioni storiche con filtri relazionali esatti",
    )
    search_decisions.add_argument("--symbol", required=True)
    search_decisions.add_argument(
        "--decision-type",
        choices=("TRADE_CANDIDATE", "NO_TRADE", "DEFER", "ESCALATE", "CANCEL_CANDIDATE"),
        default=None,
    )
    search_decisions.add_argument("--scenario-id", default=None)
    search_decisions.add_argument("--start-at", default=None)
    search_decisions.add_argument("--end-at", default=None)
    search_decisions.add_argument("--limit", type=int, default=100)
    search_decisions.set_defaults(func=cmd_search_decision_memory)

    search_no_trade = sub.add_parser(
        "search-no-trade-sessions",
        help="Cerca sessioni dichiarate senza operazioni e il relativo stato di verifica",
    )
    search_no_trade.add_argument("--symbol", required=True)
    search_no_trade.add_argument(
        "--execution-verification",
        choices=("NOT_VERIFIED", "RECONCILED_ZERO", "USER_ATTESTED_ZERO"),
        default=None,
    )
    search_no_trade.add_argument("--start-at", default=None)
    search_no_trade.add_argument("--end-at", default=None)
    search_no_trade.add_argument("--limit", type=int, default=100)
    search_no_trade.set_defaults(func=cmd_search_no_trade_sessions)
    evaluate_forecast = sub.add_parser(
        "evaluate-forecast", help="Valuta un forecast congelato usando solo barre chiuse locali"
    )
    evaluate_forecast.add_argument("--forecast-id", required=True)
    evaluate_forecast.add_argument("--evaluated-at", default=None, help="Cutoff ISO-8601; default UTC now")
    evaluate_forecast.set_defaults(func=cmd_evaluate_forecast)
    treasury = sub.add_parser(
        "sync-treasury-rates",
        help="Acquisisce la curva Treasury ufficiale nominale o reale (read-only)",
    )
    treasury.add_argument("--year", type=int, default=datetime.now(timezone.utc).year)
    treasury.add_argument("--curve", choices=("nominal", "real"), default="nominal")
    treasury.add_argument("--timeout", type=float, default=30.0)
    treasury.add_argument(
        "--source-verified",
        action="store_true",
        help="Conferma che endpoint, campi, termini/licenza e copertura siano stati revisionati",
    )
    treasury.set_defaults(func=cmd_sync_treasury_rates)
    bls = sub.add_parser(
        "sync-bls-series",
        help="Acquisisce CPI-U e total nonfarm da BLS API v1",
    )
    bls.add_argument("--start-year", type=int, required=True)
    bls.add_argument("--end-year", type=int, required=True)
    bls.add_argument("--timeout", type=float, default=30.0)
    bls.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review manuale di endpoint, serie, termini/limiti e ritardo API",
    )
    bls.set_defaults(func=cmd_sync_bls_series)
    cftc_cot = sub.add_parser("sync-cftc-cot",
        help="Acquisisce COT futures-only CFTC per COMEX gold o CME Nasdaq Mini")
    cftc_cot.add_argument("--report",choices=("GOLD","NASDAQ"),required=True)
    cftc_cot.add_argument("--timeout",type=float,default=30.0)
    cftc_cot.add_argument("--source-verified",action="store_true",
        help="Conferma la review manuale del report, mercato proxy e semantica temporale")
    cftc_cot.set_defaults(func=cmd_sync_cftc_cot)
    bls_calendar = sub.add_parser(
        "sync-bls-release-calendar",
        help="Acquisisce il calendario ufficiale BLS CPI o Employment Situation",
    )
    bls_calendar.add_argument(
        "--release-type",
        choices=("CPI", "EMPLOYMENT_SITUATION"),
        required=True,
    )
    bls_calendar.add_argument("--timeout", type=float, default=30.0)
    bls_calendar.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review manuale di pagina, fuso orario, termini e snapshot",
    )
    bls_calendar.set_defaults(func=cmd_sync_bls_release_calendar)
    bea_calendar = sub.add_parser(
        "sync-bea-release-calendar",
        help="Acquisisce il calendario ufficiale delle release BEA",
    )
    bea_calendar.add_argument("--timeout", type=float, default=30.0)
    bea_calendar.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review manuale di endpoint, fuso orario, copertura e snapshot",
    )
    bea_calendar.set_defaults(func=cmd_sync_bea_release_calendar)
    verify_release = sub.add_parser(
        "verify-macro-release",
        help="Verifica un comunicato macro ufficiale BLS/BEA e conserva la prima osservazione",
    )
    verify_release.add_argument("--input", required=True, help="JSON con publisher, event_id, title, periodo e source_url")
    verify_release.add_argument("--timeout", type=float, default=30.0)
    verify_release.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review manuale di publisher, pagina, evento, periodo e termini",
    )
    verify_release.set_defaults(func=cmd_verify_macro_release)
    macro = sub.add_parser(
        "analyze-macro",
        help="Costruisce il contesto macro point-in-time da snapshot Treasury e BLS locali",
    )
    macro.add_argument("--as-of", default=None, help="Cutoff ISO-8601; default UTC now")
    macro.set_defaults(func=cmd_analyze_macro)
    inspect_tables = sub.add_parser(
        "inspect-macro-release-tables",
        help="Ispeziona le tabelle HTML di una release ufficiale già verificata",
    )
    inspect_tables.add_argument("--verification-id", required=True)
    inspect_tables.add_argument(
        "--supplementary-evidence-id", default=None,
        help="Ispeziona una pagina supplementare già collegata alla release verificata",
    )
    inspect_tables.set_defaults(func=cmd_inspect_macro_release_tables)
    supplementary = sub.add_parser(
        "record-macro-supplementary-evidence",
        help="Archivia una pagina ufficiale supplementare già acquisita localmente",
    )
    supplementary.add_argument("--input", required=True)
    supplementary.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la relazione tra pagina supplementare, publisher, periodo e release padre",
    )
    supplementary.set_defaults(func=cmd_record_macro_supplementary_evidence)
    extract_actual = sub.add_parser(
        "extract-macro-actual",
        help="Estrae una cella numerica esatta da una release verificata primaria o supplementare",
    )
    extract_actual.add_argument("--input", required=True)
    extract_actual.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review di tabella, fingerprint, riga, colonna e semantica metrica",
    )
    extract_actual.set_defaults(func=cmd_extract_macro_actual)
    actual = sub.add_parser(
        "record-macro-actual",
        help="Registra un valore trascritto da un comunicato macro ufficiale già verificato",
    )
    actual.add_argument("--input", required=True)
    actual.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la verifica manuale di metrica, valore, unità e fase della pubblicazione",
    )
    actual.set_defaults(func=cmd_record_macro_actual)
    consensus = sub.add_parser(
        "record-consensus-observation",
        help="Registra uno snapshot consenso/estimate fornito localmente, senza fetch provider",
    )
    consensus.add_argument("--input", required=True)
    consensus.add_argument(
        "--source-verified", action="store_true",
        help="Conferma la review manuale di provider, semantica misura, diritti e provenienza",
    )
    consensus.set_defaults(func=cmd_record_consensus_observation)
    market_review = sub.add_parser("market-review-snapshot", help="Componi e salva Market Review read-only da snapshot JSON")
    market_review.add_argument("--graph", required=True, help="Evidence graph JSON")
    market_review.add_argument("--context", required=True, help="Context snapshot JSON")
    market_review.add_argument("--scenarios-config", required=True)
    market_review.set_defaults(func=cmd_market_review_snapshot)
    local_review = sub.add_parser("market-review-local", help="Market Review dall'archivio MTF locale")
    local_review.add_argument("--symbol", required=True)
    local_review.add_argument("--scenarios-config", required=True)
    local_review.set_defaults(func=cmd_market_review_local)
    review_history = sub.add_parser("market-review-history", help="Elenco cronologico Market Review persistite")
    review_history.add_argument("--symbol", required=True)
    review_history.add_argument("--limit", type=int, default=20)
    review_history.set_defaults(func=cmd_market_review_history)
    review_aggregate = sub.add_parser("market-review-aggregate", help="Aggrega Market Review persistite senza inferenze")
    review_aggregate.add_argument("--symbol", required=True)
    review_aggregate.add_argument("--limit", type=int, default=100)
    review_aggregate.add_argument("--output", default=None)
    review_aggregate.set_defaults(func=cmd_market_review_aggregate)
    daily_guard = sub.add_parser("evaluate-daily-loss-guard", help="Valuta il limite giornaliero su input snapshot JSON")
    daily_guard.add_argument("--input", required=True, help="JSON con account scope, equity e cutoff")
    daily_guard.add_argument("--output", default=None, help="Percorso JSON report opzionale")
    daily_guard.set_defaults(func=cmd_evaluate_daily_loss_guard)
    forecast_lifecycle = sub.add_parser("forecast-lifecycle")
    forecast_lifecycle.add_argument("--as-of", default=None)
    forecast_lifecycle.add_argument("--output", default=None)
    forecast_lifecycle.set_defaults(func=cmd_forecast_lifecycle)
    scenario_lifecycle = sub.add_parser("scenario-lifecycle")
    scenario_lifecycle.add_argument("--input", required=True)
    scenario_lifecycle.add_argument("--as-of", default=None)
    scenario_lifecycle.add_argument("--output", default=None)
    scenario_lifecycle.set_defaults(func=cmd_scenario_lifecycle)
    batch_outcomes = sub.add_parser("evaluate-outcome-batch", help="Valuta forecast congelati da jobs JSON e CSV locali")
    batch_outcomes.add_argument("--jobs", required=True, help="JSON array jobs forecast_id, bars_csv, evaluated_at")
    batch_outcomes.set_defaults(func=cmd_evaluate_outcome_batch)
    freeze_review = sub.add_parser("freeze-review-forecast", help="Congela forecast da review idonea e template esplicito")
    freeze_review.add_argument("--review", required=True, help="Market Review JSON")
    freeze_review.add_argument("--template", required=True, help="Template forecast JSON")
    freeze_review.set_defaults(func=cmd_freeze_review_forecast)
    lifecycle_controller = sub.add_parser("run-forecast-lifecycle-controller", help="Coordina outcome maturi, checkpoint, lifecycle e reconciliation")
    lifecycle_controller.add_argument("--jobs", required=True, help="JSON array jobs forecast_id, bars_csv, evaluated_at opzionale")
    lifecycle_controller.add_argument("--as-of", default=None)
    lifecycle_controller.add_argument("--state-path", default=None)
    lifecycle_controller.add_argument("--resume", action="store_true")
    lifecycle_controller.set_defaults(func=cmd_run_forecast_lifecycle_controller)
    pipeline = sub.add_parser("run-forecast-pipeline", help="Orchestra freeze, outcome, lifecycle e analytics da input espliciti")
    pipeline.add_argument("--config", required=True)
    pipeline.add_argument("--as-of", default=None)
    pipeline.add_argument("--output", default=None)
    pipeline.add_argument("--resume", action="store_true", help="Riprende un run persistente compatibile")
    pipeline.add_argument("--run-id", default=None, help="Identità run opzionale")
    pipeline.add_argument("--state-path", default=None, help="Path journal stato opzionale")
    pipeline.set_defaults(func=cmd_run_forecast_pipeline)
    unified_review=sub.add_parser("unified-review",help="Run review-only decision/scenario/forecast/risk pipeline from JSON bundle")
    unified_review.add_argument("--bundle",required=True,help="JSON bundle")
    unified_review.add_argument("--report-root",required=True,help="Content-addressed report directory")
    unified_review.set_defaults(func=cmd_unified_review)
    checkpoint_audit=sub.add_parser("audit-recovery-checkpoints",help="Read-only audit pipeline checkpoint JSON files")
    checkpoint_audit.add_argument("--paths",required=True,help="JSON array of checkpoint state file paths")
    checkpoint_audit.add_argument("--output",default=None)
    checkpoint_audit.set_defaults(func=cmd_checkpoint_audit)
    provenance = sub.add_parser("verify-pipeline-provenance", help="Verifica manifest e hashes degli input pipeline")
    provenance.add_argument("--manifest", required=True, help="Manifest provenance JSON")
    provenance.add_argument("--skip-files", action="store_true", help="Verifica solo hash interno del manifest")
    provenance.set_defaults(func=cmd_verify_pipeline_provenance)
    audit_suite = sub.add_parser("intelligence-audit-suite", help="Audit integrato read-only forecast, feedback, decision memory e scenario")
    audit_suite.add_argument("--symbol", required=True)
    audit_suite.add_argument("--as-of", default=None)
    audit_suite.add_argument("--scenario-evaluations", default=None)
    audit_suite.add_argument("--min-forecast-sample", type=int, default=20)
    audit_suite.add_argument("--output", default=None)
    audit_suite.set_defaults(func=cmd_intelligence_audit_suite)
    return parser




def cmd_evaluate_daily_loss_guard(args: argparse.Namespace) -> int:
    from .daily_loss_guard import evaluate_daily_loss_guard, daily_loss_guard_to_dict
    payload=json.loads(Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(payload,dict):
        raise ValueError("Daily loss guard input must be a JSON object")
    result=evaluate_daily_loss_guard(account_scope=payload.get("account_scope"),
        session_start_equity=payload.get("session_start_equity"),
        current_equity=payload.get("current_equity"),
        session_start_at=payload.get("session_start_at"),
        as_of=payload.get("as_of"),
        max_daily_loss_fraction=payload.get("max_daily_loss_fraction"))
    report=daily_loss_guard_to_dict(result)
    output=json.dumps(report,indent=2,sort_keys=True)
    if args.output:
        target=Path(args.output)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(output+"\n",encoding="utf-8")
    print(output)
    return 0 if result.status=="WITHIN_LIMIT" else 2

def cmd_market_review_snapshot(args: argparse.Namespace) -> int:
    """Compose and persist a read-only review from frozen JSON snapshots."""
    from .market_review import build_market_review
    try:
        graph = json.loads(Path(args.graph).read_text(encoding="utf-8"))
        context = json.loads(Path(args.context).read_text(encoding="utf-8"))
        definitions = _load_scenario_definitions(args.scenarios_config)
        report = build_market_review(graph, definitions, context)
        settings.ensure_directories()
        safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in report["instrument"])
        target_dir = settings.data_dir / "market_reviews" / safe_symbol
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f'{report["review_id"]}.json'
        temp = target.with_suffix(target.suffix + ".tmp")
        temp.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        temp.replace(target)
    except (ValueError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "PERSISTED", "review_id": report["review_id"],
        "instrument": report["instrument"], "as_of": report["as_of"],
        "scenario_statuses": [{"scenario_id": item.get("scenario_id"), "status": item.get("status")} for item in report["scenarios"]],
        "decision_classification": report["decision_assessment"]["classification"],
        "risk_review": report["risk_review"], "execution": report["execution"],
        "fingerprint": report["input_fingerprint"], "output_path": str(target),
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_verify_pipeline_provenance(args: argparse.Namespace) -> int:
    """Verify a provenance manifest and, unless skipped, its referenced files."""
    from .pipeline_provenance import verify_manifest

    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        result = verify_manifest(manifest, verify_files=not args.skip_files)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result = {"valid": False, "error": f"{type(exc).__name__}: {exc}"}
    output = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    print(output)
    return 0 if result.get("valid") and result.get("files_valid", True) else 2



def cmd_market_review_local(args: argparse.Namespace) -> int:
    """Build a review from the persisted MTF context (no manually supplied graph)."""
    from .market_review import build_market_review
    try:
        safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
        context_path = settings.market_data_dir / "features" / safe_symbol / "multi_timeframe_context.json"
        if not context_path.exists():
            raise ValueError(f"Persisted multi-timeframe context not found: {context_path}; run analyze-mtf first")
        context = json.loads(context_path.read_text(encoding="utf-8"))
        graph = context.get("evidence_graph")
        if not isinstance(graph, dict):
            raise ValueError("Persisted MTF context lacks a merged evidence_graph")
        if graph.get("instrument") != args.symbol or context.get("instrument") != args.symbol:
            raise ValueError("Persisted context instrument mismatch; refusing review")
        if graph.get("as_of") != context.get("as_of"):
            raise ValueError("Persisted graph/context cutoff mismatch; refusing review")
        definitions = _load_scenario_definitions(args.scenarios_config)
        report = build_market_review(graph, definitions, context)
        settings.ensure_directories()
        target_dir = settings.data_dir / "market_reviews" / safe_symbol
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f'{report["review_id"]}.json'
        temp = target.with_suffix(target.suffix + ".tmp")
        temp.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        temp.replace(target)
    except (ValueError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps({"status": "PERSISTED", "mode": "LOCAL_ARCHIVE", "review_id": report["review_id"],
        "instrument": report["instrument"], "as_of": report["as_of"],
        "scenario_statuses": [{"scenario_id": item.get("scenario_id"), "status": item.get("status")} for item in report["scenarios"]],
        "decision_classification": report["decision_assessment"]["classification"],
        "risk_review": report["risk_review"], "execution": report["execution"],
        "fingerprint": report["input_fingerprint"], "context_path": str(context_path), "output_path": str(target)}, indent=2, ensure_ascii=False))
    return 0


def cmd_market_review_history(args: argparse.Namespace) -> int:
    """List persisted Market Reviews in chronological order, read-only."""
    if args.limit < 0:
        print("--limit cannot be negative", file=sys.stderr)
        return 2
    safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
    root = settings.data_dir / "market_reviews" / safe_symbol
    if not root.exists():
        print(json.dumps({"status":"EMPTY","instrument":args.symbol,"reviews":[]},indent=2,ensure_ascii=False))
        return 0
    records=[]
    for path in root.glob("mr_*.json"):
        try:
            item=json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(item,dict) or item.get("instrument") != args.symbol or not isinstance(item.get("as_of"),str):
                continue
            records.append({"review_id":item.get("review_id"),"as_of":item.get("as_of"),
                "decision_classification":item.get("decision_assessment",{}).get("classification"),
                "coverage_status":item.get("coverage_integrity",{}).get("status","NOT_REPORTED"),
                "scenario_statuses":[s.get("status") for s in item.get("scenarios",[]) if isinstance(s,dict)],
                "fingerprint":item.get("input_fingerprint"),"file":path.name})
        except (OSError,json.JSONDecodeError):
            continue
    records.sort(key=lambda x:(x["as_of"],x.get("review_id") or ""),reverse=True)
    records=records[:args.limit]
    print(json.dumps({"status":"AVAILABLE" if records else "EMPTY","instrument":args.symbol,"count":len(records),"reviews":records},indent=2,ensure_ascii=False,allow_nan=False))
    return 0


def cmd_forecast_lifecycle(args):
    from .forecast_lifecycle import build_forecast_lifecycle_report
    settings.ensure_directories()
    report=build_forecast_lifecycle_report(settings.data_dir / 'forecast_ledger',as_of=args.as_of or datetime.now(timezone.utc).isoformat())
    output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
    if args.output:
        target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True); target.write_text(output+'\n',encoding='utf-8')
    print(output); return 0

def cmd_scenario_lifecycle(args):
    from .scenario_lifecycle import project_scenario_lifecycle
    payload=json.loads(Path(args.input).read_text(encoding='utf-8')); evaluations=payload.get('evaluations') if isinstance(payload,dict) else payload
    report=project_scenario_lifecycle(evaluations,as_of=args.as_of or datetime.now(timezone.utc).isoformat())
    output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
    if args.output:
        target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True); target.write_text(output+'\n',encoding='utf-8')
    print(output); return 0

def cmd_run_forecast_lifecycle_controller(args):
    from .forecast_lifecycle_controller import run_forecast_lifecycle_controller
    try:
        jobs=json.loads(Path(args.jobs).read_text(encoding="utf-8"))
        settings.ensure_directories()
        report=run_forecast_lifecycle_controller(settings.data_dir/"forecast_ledger",jobs,
            as_of=args.as_of,state_path=args.state_path,resume=args.resume)
        output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
        print(output)
        return 0 if report["status"]=="COMPLETED" else 2
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2,ensure_ascii=False),file=sys.stderr)
        return 1

def cmd_run_forecast_pipeline(args: argparse.Namespace) -> int:
    from .forecast_pipeline_orchestrator import run_forecast_pipeline
    try:
        settings.ensure_directories()
        report=run_forecast_pipeline(args.config, settings.data_dir / "forecast_ledger", as_of=args.as_of, resume=args.resume, run_id=args.run_id, state_path=args.state_path)
        output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
        if args.output:
            target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(output+"\\n",encoding="utf-8")
        print(output); return 0
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2,ensure_ascii=False),file=sys.stderr)
        return 1

def cmd_intelligence_audit_suite(args: argparse.Namespace) -> int:
    """Run a composed read-only audit over local forecast and decision archives."""
    from .intelligence_audit_suite import run_intelligence_audit_suite
    try:
        if args.min_forecast_sample < 1:
            raise ValueError("--min-forecast-sample must be >= 1")
        settings.ensure_directories()
        scenario_evaluations = None
        if args.scenario_evaluations:
            payload = json.loads(Path(args.scenario_evaluations).read_text(encoding="utf-8"))
            scenario_evaluations = payload.get("evaluations") if isinstance(payload, dict) else payload
            if not isinstance(scenario_evaluations, list):
                raise ValueError("scenario evaluations must be a list or an object containing evaluations")
        report = run_intelligence_audit_suite(
            instrument=args.symbol,
            forecast_root=settings.data_dir / "forecast_ledger",
            decision_root=settings.data_dir / "decision_memory",
            scenario_evaluations=scenario_evaluations,
            as_of=args.as_of,
            min_forecast_sample=args.min_forecast_sample,
        )
        encoded = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        target = Path(args.output) if args.output else (
            settings.data_dir / "intelligence_audits" /
            "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol) /
            (report["suite_hash"] + ".json")
        )
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_text(encoding="utf-8") != encoded:
                raise FileExistsError(f"Audit report collision: {target}")
        else:
            temp = target.with_suffix(target.suffix + ".tmp")
            temp.write_text(encoded, encoding="utf-8")
            temp.replace(target)
        print(json.dumps({"status": report["status"], "instrument": report["instrument"],
            "as_of": report["as_of"], "section_statuses": report["section_statuses"],
            "suite_hash": report["suite_hash"], "output_path": str(target),
            "execution_authorized": False, "order_submission_allowed": False,
            "live_trading_enabled": False}, indent=2, ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}",
            "execution_authorized": False, "order_submission_allowed": False,
            "live_trading_enabled": False}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


def cmd_freeze_review_forecast(args: argparse.Namespace) -> int:
    """Freeze a forecast only from an eligible review and explicit template."""
    from .scenario_forecast_pipeline import freeze_review_forecast
    try:
        review = json.loads(Path(args.review).read_text(encoding="utf-8"))
        template = json.loads(Path(args.template).read_text(encoding="utf-8"))
        settings.ensure_directories()
        result = freeze_review_forecast(review, template, settings.data_dir / "forecast_ledger")
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0


def cmd_evaluate_outcome_batch(args: argparse.Namespace) -> int:
    from .outcome_batch import evaluate_outcome_batch
    try:
        jobs = json.loads(Path(args.jobs).read_text(encoding="utf-8"))
        settings.ensure_directories()
        report = evaluate_outcome_batch(settings.data_dir / "forecast_ledger", jobs)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2,ensure_ascii=False),file=sys.stderr)
        return 1
    print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False))
    return 0 if report["failed_count"] == 0 else 2


def cmd_market_review_aggregate(args: argparse.Namespace) -> int:
    """Summarize persisted Market Review archive descriptively."""
    from .market_review_aggregate import aggregate_market_reviews
    try:
        settings.ensure_directories()
        report=aggregate_market_reviews(settings.data_dir/"market_reviews",instrument=args.symbol,limit=args.limit)
        output=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
        if args.output:
            target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(output+"\n",encoding="utf-8")
        print(output)
        return 0 if report["status"]=="AVAILABLE" else 2
    except (ValueError,OSError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}"},indent=2),file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

