"""Append-only Decision Memory and explicit No-Trade Session records.

These records document assessments and declared session outcomes. They never
submit orders, authorize execution, or infer zero executions from missing data.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any


DECISION_SCHEMA_VERSION = "decision-record/0.1.0"
NO_TRADE_SESSION_SCHEMA_VERSION = "no-trade-session/0.1.0"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_DECISION_TYPES = {
    "TRADE_CANDIDATE", "NO_TRADE", "DEFER", "ESCALATE", "CANCEL_CANDIDATE",
}
_AUTHORIZATION_STATES = {
    "NOT_REQUESTED", "PENDING", "APPROVED_EXTERNALLY", "REJECTED", "REVOKED",
}
_RISK_STATES = {"NOT_ASSESSED", "ASSESSED", "BLOCKED"}
_EXECUTION_VERIFICATION = {
    "NOT_VERIFIED", "RECONCILED_ZERO", "USER_ATTESTED_ZERO",
}


class DecisionMemoryError(ValueError):
    """Invalid, inconsistent, or conflicting Decision Memory record."""


class DecisionMemoryConflict(DecisionMemoryError):
    """An immutable decision or session ID already exists with other content."""


def _canonical(value: dict) -> bytes:
    try:
        return (
            json.dumps(
                value, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            ) + "\n"
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise DecisionMemoryError(f"Record is not canonical JSON: {exc}") from exc


def _timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DecisionMemoryError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DecisionMemoryError(f"{field} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise DecisionMemoryError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise DecisionMemoryError(f"{field} must be a safe 1-128 character identifier")
    return value


def _nonempty(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DecisionMemoryError(f"{field} must be a non-empty string")
    return value.strip()


def _refs(value: Any, cutoff: str, field: str) -> list[dict]:
    if not isinstance(value, list):
        raise DecisionMemoryError(f"{field} must be a list")
    result = []
    seen = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise DecisionMemoryError(f"{field}[{index}] must be an object")
        ref_id = _id(item.get("ref_id"), f"{field}[{index}].ref_id")
        if ref_id in seen:
            raise DecisionMemoryError(f"{field} contains duplicate ref_id: {ref_id}")
        seen.add(ref_id)
        available_at = _timestamp(item.get("available_at"), f"{field}[{index}].available_at")
        if available_at > cutoff:
            raise DecisionMemoryError(f"{field}[{index}] was unavailable at the decision cutoff")
        result.append({**item, "ref_id": ref_id, "available_at": available_at})
    return result


def validate_decision(record: dict, *, require_reference_bar_time: bool = False) -> dict:
    if not isinstance(record, dict):
        raise DecisionMemoryError("Decision record must be an object")
    result = dict(record)
    if result.get("schema_version", DECISION_SCHEMA_VERSION) != DECISION_SCHEMA_VERSION:
        raise DecisionMemoryError("Unsupported decision schema_version")
    result["schema_version"] = DECISION_SCHEMA_VERSION
    result["decision_id"] = _id(result.get("decision_id"), "decision_id")
    result["instrument"] = _nonempty(result.get("instrument"), "instrument").upper()
    result["decision_at"] = _timestamp(result.get("decision_at"), "decision_at")
    result["recorded_at"] = _timestamp(result.get("recorded_at"), "recorded_at")
    result["information_cutoff"] = _timestamp(
        result.get("information_cutoff"), "information_cutoff"
    )
    if result["information_cutoff"] > result["decision_at"]:
        raise DecisionMemoryError("information_cutoff cannot follow decision_at")
    if result["recorded_at"] < result["decision_at"]:
        raise DecisionMemoryError("recorded_at cannot precede decision_at")
    reference_fields=("reference_price","reference_available_at","reference_bar_time")
    reference_present=any(result.get(field) is not None for field in reference_fields)
    if reference_present:
        missing=[field for field in reference_fields if result.get(field) is None]
        if require_reference_bar_time and missing:
            raise DecisionMemoryError("new reference-price records require price, bar time and availability together")
        price=result.get("reference_price")
        if price is not None:
            if isinstance(price,bool):
                raise DecisionMemoryError("reference_price must be a finite positive number")
            try:
                price_value=float(price)
            except (TypeError,ValueError,OverflowError) as exc:
                raise DecisionMemoryError("reference_price must be a finite positive number") from exc
            if not math.isfinite(price_value) or price_value<=0:
                raise DecisionMemoryError("reference_price must be a finite positive number")
            if require_reference_bar_time:
                result["reference_price"]=price_value

        available_at=None
        bar_time=None
        if result.get("reference_available_at") is not None:
            available_at=_timestamp(result["reference_available_at"],"reference_available_at")
        if result.get("reference_bar_time") is not None:
            bar_time=_timestamp(result["reference_bar_time"],"reference_bar_time")
        cutoff_time=datetime.fromisoformat(result["information_cutoff"].replace("Z","+00:00"))
        decision_time=datetime.fromisoformat(result["decision_at"].replace("Z","+00:00"))
        if available_at is not None:
            available_time=datetime.fromisoformat(available_at.replace("Z","+00:00"))
            if available_time>cutoff_time or available_time>decision_time:
                raise DecisionMemoryError("reference_available_at cannot follow decision cutoff or decision time")
        if bar_time is not None:
            bar_datetime=datetime.fromisoformat(bar_time.replace("Z","+00:00"))
            if available_at is None or bar_datetime>datetime.fromisoformat(available_at.replace("Z","+00:00")):
                raise DecisionMemoryError("reference_bar_time cannot follow reference availability")
        # New records are normalized to UTC. Historical records are validated
        # without rewriting their original timestamp strings or payload hashes.
        if require_reference_bar_time:
            result["reference_available_at"]=available_at
            result["reference_bar_time"]=bar_time
    decision_type = result.get("decision_type")
    if not isinstance(decision_type, str) or decision_type not in _DECISION_TYPES:
        raise DecisionMemoryError("Unsupported decision_type")
    actor = result.get("actor")
    if not isinstance(actor, dict):
        raise DecisionMemoryError("actor must be an object")
    actor_type = actor.get("type")
    if not isinstance(actor_type, str) or actor_type not in {"HUMAN", "SYSTEM", "HYBRID"}:
        raise DecisionMemoryError("actor.type must be HUMAN, SYSTEM or HYBRID")
    result["actor"] = {
        **actor,
        "type": actor_type,
        "id": _nonempty(actor.get("id"), "actor.id"),
    }
    result["rationale"] = _nonempty(result.get("rationale"), "rationale")
    result["scenario_refs"] = result.get("scenario_refs", [])
    if not isinstance(result["scenario_refs"], list):
        raise DecisionMemoryError("scenario_refs must be a list")
    for index, item in enumerate(result["scenario_refs"]):
        if not isinstance(item, dict):
            raise DecisionMemoryError(f"scenario_refs[{index}] must be an object")
        _id(item.get("scenario_id"), f"scenario_refs[{index}].scenario_id")
        if not isinstance(item.get("status"), str) or not item["status"].strip():
            raise DecisionMemoryError(f"scenario_refs[{index}].status is required")
    result["forecast_refs"] = result.get("forecast_refs", [])
    if not isinstance(result["forecast_refs"], list):
        raise DecisionMemoryError("forecast_refs must be a list")
    seen_forecasts = set()
    for index, item in enumerate(result["forecast_refs"]):
        if not isinstance(item, dict):
            raise DecisionMemoryError(f"forecast_refs[{index}] must be an object")
        forecast_id = _id(item.get("forecast_id"), f"forecast_refs[{index}].forecast_id")
        if forecast_id in seen_forecasts:
            raise DecisionMemoryError(f"Duplicate forecast_id: {forecast_id}")
        seen_forecasts.add(forecast_id)
    result["analysis_refs"] = _refs(
        result.get("analysis_refs", []), result["information_cutoff"], "analysis_refs"
    )
    result["evidence_refs"] = _refs(
        result.get("evidence_refs", []), result["information_cutoff"], "evidence_refs"
    )
    for field in ("disagreements", "risk_assessment", "authorization", "context_refs"):
        if not isinstance(result.get(field), dict):
            raise DecisionMemoryError(f"{field} must be an object")
    risk = result["risk_assessment"]
    if not isinstance(risk.get("status"), str) or risk.get("status") not in _RISK_STATES:
        raise DecisionMemoryError("risk_assessment.status is unsupported")
    authorization = result["authorization"]
    if not isinstance(authorization.get("status"), str) or authorization.get("status") not in _AUTHORIZATION_STATES:
        raise DecisionMemoryError("authorization.status is unsupported")
    if authorization["status"] == "APPROVED_EXTERNALLY":
        _nonempty(authorization.get("approval_reference"), "authorization.approval_reference")
        _nonempty(authorization.get("scope"), "authorization.scope")
        approval_evidence_ref = _id(
            authorization.get("approval_evidence_ref"),
            "authorization.approval_evidence_ref",
        )
        if approval_evidence_ref not in {
            item["ref_id"] for item in result["evidence_refs"]
        }:
            raise DecisionMemoryError(
                "External approval must link to evidence available at the decision cutoff"
            )
    if decision_type == "NO_TRADE" and authorization.get("status") == "APPROVED_EXTERNALLY":
        raise DecisionMemoryError("NO_TRADE decision cannot claim external execution approval")
    if "execution" in result:
        raise DecisionMemoryError("Decision Memory cannot claim an execution record")
    result["execution_status"] = "NOT_PERFORMED_BY_DECISION_MEMORY"
    result["limitations"] = result.get("limitations", [])
    if not isinstance(result["limitations"], list) or not all(
        isinstance(item, str) and item.strip() for item in result["limitations"]
    ):
        raise DecisionMemoryError("limitations must be a list of non-empty strings")
    result["limitations"] = list(result["limitations"])
    for limitation in (
        "TRADE_CANDIDATE does not authorize or submit an order.",
        "External authorization observations are not independently authenticated by this module.",
        "The payload SHA-256 detects mismatches but is not a digital signature.",
    ):
        if limitation not in result["limitations"]:
            result["limitations"].append(limitation)
    return result


def validate_no_trade_session(record: dict) -> dict:
    if not isinstance(record, dict):
        raise DecisionMemoryError("No-trade session must be an object")
    result = dict(record)
    if result.get("schema_version", NO_TRADE_SESSION_SCHEMA_VERSION) != NO_TRADE_SESSION_SCHEMA_VERSION:
        raise DecisionMemoryError("Unsupported no-trade session schema_version")
    result["schema_version"] = NO_TRADE_SESSION_SCHEMA_VERSION
    result["session_id"] = _id(result.get("session_id"), "session_id")
    result["instrument"] = _nonempty(result.get("instrument"), "instrument").upper()
    result["session_start_at"] = _timestamp(result.get("session_start_at"), "session_start_at")
    result["session_end_at"] = _timestamp(result.get("session_end_at"), "session_end_at")
    result["recorded_at"] = _timestamp(result.get("recorded_at"), "recorded_at")
    if result["session_end_at"] <= result["session_start_at"]:
        raise DecisionMemoryError("session_end_at must follow session_start_at")
    if result["recorded_at"] < result["session_end_at"]:
        raise DecisionMemoryError("recorded_at cannot precede session_end_at")
    if result.get("session_result") != "NO_TRADE_DECLARED":
        raise DecisionMemoryError("session_result must be NO_TRADE_DECLARED")
    result["closure_reason"] = _nonempty(result.get("closure_reason"), "closure_reason")
    result["decision_ids"] = result.get("decision_ids", [])
    if not isinstance(result["decision_ids"], list):
        raise DecisionMemoryError("decision_ids must be a list")
    normalized_ids = [_id(item, f"decision_ids[{i}]") for i, item in enumerate(result["decision_ids"])]
    if len(set(normalized_ids)) != len(normalized_ids):
        raise DecisionMemoryError("decision_ids must be unique")
    result["decision_ids"] = normalized_ids
    verification = result.get("execution_verification")
    if not isinstance(verification, dict) or not isinstance(verification.get("status"), str) or verification.get("status") not in _EXECUTION_VERIFICATION:
        raise DecisionMemoryError("execution_verification.status is unsupported")
    verification_refs = verification.get("evidence_refs", [])
    result["execution_verification"] = {
        **verification,
        "evidence_refs": _refs(
            verification_refs, result["recorded_at"], "execution_verification.evidence_refs"
        ),
    }
    if verification["status"] == "RECONCILED_ZERO" and not result["execution_verification"]["evidence_refs"]:
        raise DecisionMemoryError("RECONCILED_ZERO requires reconciliation evidence")
    if verification["status"] == "USER_ATTESTED_ZERO":
        _nonempty(verification.get("attested_by"), "execution_verification.attested_by")
    result["limitations"] = result.get("limitations", [])
    if not isinstance(result["limitations"], list) or not all(
        isinstance(item, str) and item.strip() for item in result["limitations"]
    ):
        raise DecisionMemoryError("limitations must be a list of non-empty strings")
    result["limitations"] = list(result["limitations"])
    for limitation in (
        "NO_TRADE_DECLARED does not prove absence of external execution.",
        "Evidence references and user attestations are not independently authenticated by this module.",
        "The payload SHA-256 detects mismatches but is not a digital signature.",
    ):
        if limitation not in result["limitations"]:
            result["limitations"].append(limitation)
    return result


def _reject_json_constant(value: str):
    raise DecisionMemoryError(f"Non-standard JSON constant is not accepted: {value}")


def _reject_duplicate_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DecisionMemoryError(f"Duplicate JSON object key is not accepted: {key}")
        result[key] = value
    return result


def _read(path: Path) -> dict:
    try:
        envelope = json.loads(
            path.read_text(encoding="utf-8"),
            parse_constant=_reject_json_constant,
            object_pairs_hook=_reject_duplicate_json_pairs,
        )
    except (OSError, json.JSONDecodeError, DecisionMemoryError) as exc:
        raise DecisionMemoryError(f"Cannot read immutable memory record {path}: {exc}") from exc
    if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
        raise DecisionMemoryError(f"Malformed memory envelope: {path}")
    expected = hashlib.sha256(_canonical(envelope["payload"])).hexdigest()
    if envelope.get("payload_sha256") != expected:
        raise DecisionMemoryError(f"Memory payload hash mismatch: {path}")
    return envelope["payload"]


def _write(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    envelope = {
        "payload": payload,
        "payload_sha256": hashlib.sha256(_canonical(payload)).hexdigest(),
    }
    try:
        with path.open("xb") as stream:
            stream.write(_canonical(envelope))
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if _canonical(_read(path)) == _canonical(payload):
            return path
        raise DecisionMemoryConflict(f"Immutable record already exists with different content: {path}")
    except OSError as exc:
        raise DecisionMemoryError(f"Cannot persist memory record {path}: {exc}") from exc
    return path


def _validate_forecast_links(forecast_root: str | Path, decision: dict) -> None:
    if not decision["forecast_refs"]:
        return
    from .forecast_ledger import ForecastLedgerError, load_forecast

    for reference in decision["forecast_refs"]:
        try:
            forecast = load_forecast(forecast_root, reference["forecast_id"])
        except (ForecastLedgerError, OSError) as exc:
            raise DecisionMemoryError(
                f"Decision references an unavailable forecast: {reference['forecast_id']}"
            ) from exc
        if forecast["instrument"].strip().upper() != decision["instrument"]:
            raise DecisionMemoryError("Referenced forecast instrument differs from decision")
        if forecast["issued_at"] > decision["decision_at"]:
            raise DecisionMemoryError("Decision cannot reference a forecast issued in its future")
        if forecast["information_cutoff"] > decision["information_cutoff"]:
            raise DecisionMemoryError("Referenced forecast contains information after decision cutoff")
        forecast_scenario_id = forecast.get("scenario", {}).get("scenario_id") if isinstance(forecast.get("scenario"), dict) else None
        if forecast_scenario_id:
            decision_scenario_ids = {item["scenario_id"] for item in decision["scenario_refs"]}
            if forecast_scenario_id not in decision_scenario_ids:
                raise DecisionMemoryError(
                    "Referenced forecast scenario is not linked in scenario_refs"
                )


def _validate_session_links(root: str | Path, session: dict, *, forecast_root: str | Path | None = None) -> None:
    start_at = session["session_start_at"]
    end_at = session["session_end_at"]
    for decision_id in session["decision_ids"]:
        decision_path = Path(root) / "decisions" / f"{decision_id}.json"
        if not decision_path.is_file():
            raise DecisionMemoryError(
                f"No-trade session references an unavailable decision: {decision_id}"
            )
        decision = load_decision(root, decision_id, forecast_root=forecast_root)
        if decision["instrument"] != session["instrument"]:
            raise DecisionMemoryError("No-trade session decision instrument mismatch")
        if not start_at <= decision["decision_at"] <= end_at:
            raise DecisionMemoryError("No-trade session contains a decision outside its interval")


def record_decision(
    root: str | Path,
    record: dict,
    *,
    forecast_root: str | Path | None = None,
) -> Path:
    validated = validate_decision(record, require_reference_bar_time=True)
    _validate_forecast_links(forecast_root if forecast_root is not None else root, validated)
    return _write(Path(root) / "decisions" / f"{validated['decision_id']}.json", validated)


def load_decision(
    root: str | Path,
    decision_id: str,
    *,
    forecast_root: str | Path | None = None,
) -> dict:
    safe_id = _id(decision_id, "decision_id")
    payload = _read(Path(root) / "decisions" / f"{safe_id}.json")
    if validate_decision(payload) != payload:
        raise DecisionMemoryError("Stored decision is not normalized")
    _validate_forecast_links(forecast_root if forecast_root is not None else root, payload)
    return payload


def list_decisions(
    root: str | Path,
    *,
    instrument: str | None = None,
    forecast_root: str | Path | None = None,
) -> list[dict]:
    directory = Path(root) / "decisions"
    if not directory.exists():
        return []
    records = []
    for path in sorted(directory.glob("*.json")):
        payload = _read(path)
        if validate_decision(payload) != payload:
            raise DecisionMemoryError(f"Stored decision is not normalized: {path}")
        _validate_forecast_links(forecast_root if forecast_root is not None else root, payload)
        if instrument is None or payload["instrument"] == instrument.strip().upper():
            records.append(payload)
    return records




def validate_decision_revision(record: dict) -> dict:
    """Validate an immutable revision event without mutating its parent decision."""
    if not isinstance(record, dict):
        raise DecisionMemoryError("Decision revision must be an object")
    result = dict(record)
    if result.get("schema_version", "decision-revision/0.1.0") != "decision-revision/0.1.0":
        raise DecisionMemoryError("Unsupported decision revision schema_version")
    result["schema_version"] = "decision-revision/0.1.0"
    result["revision_id"] = _id(result.get("revision_id"), "revision_id")
    result["decision_id"] = _id(result.get("decision_id"), "decision_id")
    result["instrument"] = _nonempty(result.get("instrument"), "instrument").upper()
    result["revision_at"] = _timestamp(result.get("revision_at"), "revision_at")
    result["information_cutoff"] = _timestamp(result.get("information_cutoff"), "information_cutoff")
    if result["information_cutoff"] > result["revision_at"]:
        raise DecisionMemoryError("revision information cutoff cannot follow revision_at")
    result["revision_reason"] = _nonempty(result.get("revision_reason"), "revision_reason")
    for field in ("previous_payload_sha256", "proposed_payload_sha256"):
        value = result.get(field)
        if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
            raise DecisionMemoryError(f"{field} must be a SHA-256 hex digest")
    changed = result.get("changed_fields")
    if not isinstance(changed, list) or not changed or any(not isinstance(x, str) or not x.strip() for x in changed):
        raise DecisionMemoryError("changed_fields must be a non-empty list of names")
    if len(set(changed)) != len(changed):
        raise DecisionMemoryError("changed_fields must be unique")
    snapshot = result.get("proposed_snapshot")
    if not isinstance(snapshot, dict):
        raise DecisionMemoryError("proposed_snapshot must be an object")
    if hashlib.sha256(_canonical(snapshot)).hexdigest() != result["proposed_payload_sha256"]:
        raise DecisionMemoryError("proposed_payload_sha256 does not match proposed_snapshot")
    if "execution" in snapshot or snapshot.get("execution_authorized") is True or snapshot.get("order_submission_allowed") is True or snapshot.get("live_trading_enabled") is True:
        raise DecisionMemoryError("Decision revision cannot claim execution authority or execution")
    result["changed_fields"] = sorted(changed)
    result["proposed_snapshot"] = snapshot
    result["limitations"] = result.get("limitations", [])
    if not isinstance(result["limitations"], list) or not all(isinstance(x, str) and x.strip() for x in result["limitations"]):
        raise DecisionMemoryError("revision limitations must be a list of non-empty strings")
    for limitation in (
        "A revision event never overwrites the original immutable decision.",
        "A revision records a new assessment, not an execution, fill, or authorization.",
    ):
        if limitation not in result["limitations"]:
            result["limitations"].append(limitation)
    return result


def record_decision_revision(
    root: str | Path,
    record: dict,
    *,
    forecast_root: str | Path | None = None,
) -> Path:
    validated = validate_decision_revision(record)
    decision_path = Path(root) / "decisions" / f"{validated['decision_id']}.json"
    if not decision_path.is_file():
        raise DecisionMemoryError("A decision revision must reference an existing immutable decision")
    parent = load_decision(root, validated["decision_id"], forecast_root=forecast_root)
    if parent["instrument"] != validated["instrument"]:
        raise DecisionMemoryError("Decision revision instrument differs from parent")
    parent_digest = hashlib.sha256(_canonical(parent)).hexdigest()
    if parent_digest != validated["previous_payload_sha256"]:
        raise DecisionMemoryError("previous_payload_sha256 does not match immutable parent decision")
    path = _write(
        Path(root) / "decision_revisions" / validated["decision_id"] / f"{validated['revision_id']}.json",
        validated,
    )
    # Verify the durable envelope and its payload digest after persistence.
    stored = _read(path)
    if _canonical(stored) != _canonical(validated):
        raise DecisionMemoryError("Decision revision read-back differs from persisted payload")
    if validate_decision_revision(stored) != stored:
        raise DecisionMemoryError("Decision revision read-back is not normalized")
    return path


def list_decision_revisions(
    root: str | Path,
    *,
    decision_id: str | None = None,
    forecast_root: str | Path | None = None,
) -> list[dict]:
    base = Path(root) / "decision_revisions"
    if not base.exists():
        return []
    if decision_id is not None:
        safe_id = _id(decision_id, "decision_id")
        paths = sorted((base / safe_id).glob("*.json")) if (base / safe_id).is_dir() else []
    else:
        paths = sorted(base.glob("*/*.json"))
    revisions = []
    for path in paths:
        payload = _read(path)
        if validate_decision_revision(payload) != payload:
            raise DecisionMemoryError(f"Stored decision revision is not normalized: {path}")
        parent_path = Path(root) / "decisions" / f"{payload['decision_id']}.json"
        if not parent_path.is_file():
            raise DecisionMemoryError(f"Decision revision parent is missing: {payload['decision_id']}")
        parent = load_decision(root, payload["decision_id"], forecast_root=forecast_root)
        parent_digest = hashlib.sha256(_canonical(parent)).hexdigest()
        if parent_digest != payload["previous_payload_sha256"]:
            raise DecisionMemoryError(f"Decision revision parent hash mismatch: {path}")
        revisions.append(payload)
    revisions.sort(key=lambda x: (x["revision_at"], x["decision_id"], x["revision_id"]))
    return revisions


def record_no_trade_session(
    root: str | Path,
    record: dict,
    *,
    forecast_root: str | Path | None = None,
) -> Path:
    validated = validate_no_trade_session(record)
    _validate_session_links(root, validated, forecast_root=forecast_root)
    return _write(
        Path(root) / "no_trade_sessions" / f"{validated['session_id']}.json",
        validated,
    )


def load_no_trade_session(
    root: str | Path,
    session_id: str,
    *,
    forecast_root: str | Path | None = None,
) -> dict:
    safe_id = _id(session_id, "session_id")
    payload = _read(Path(root) / "no_trade_sessions" / f"{safe_id}.json")
    if validate_no_trade_session(payload) != payload:
        raise DecisionMemoryError("Stored no-trade session is not normalized")
    _validate_session_links(root, payload, forecast_root=forecast_root)
    return payload


def list_no_trade_sessions(
    root: str | Path,
    *,
    instrument: str | None = None,
    forecast_root: str | Path | None = None,
) -> list[dict]:
    directory = Path(root) / "no_trade_sessions"
    if not directory.exists():
        return []
    records = []
    for path in sorted(directory.glob("*.json")):
        payload = _read(path)
        if validate_no_trade_session(payload) != payload:
            raise DecisionMemoryError(f"Stored no-trade session is not normalized: {path}")
        _validate_session_links(root, payload, forecast_root=forecast_root)
        if instrument is None or payload["instrument"] == instrument.strip().upper():
            records.append(payload)
    return records

def search_decisions(
    root: str | Path,
    *,
    instrument: str,
    decision_type: str | None = None,
    scenario_id: str | None = None,
    start_at: str | None = None,
    end_at: str | None = None,
    limit: int = 100,
    forecast_root: str | Path | None = None,
) -> dict:
    """Retrieve decisions by exact relational filters; no semantic ranking."""
    normalized_instrument = _nonempty(instrument, "instrument").upper()
    if decision_type is not None and (
        not isinstance(decision_type, str) or decision_type not in _DECISION_TYPES
    ):
        raise DecisionMemoryError("Unsupported decision_type filter")
    if scenario_id is not None:
        scenario_id = _id(scenario_id, "scenario_id")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise DecisionMemoryError("limit must be an integer between 1 and 1000")
    lower = _timestamp(start_at, "start_at") if start_at is not None else None
    upper = _timestamp(end_at, "end_at") if end_at is not None else None
    if lower is not None and upper is not None and upper < lower:
        raise DecisionMemoryError("end_at cannot precede start_at")

    matches = []
    for decision in list_decisions(
        root, instrument=normalized_instrument, forecast_root=forecast_root
    ):
        if decision_type is not None and decision["decision_type"] != decision_type:
            continue
        if scenario_id is not None and not any(
            item["scenario_id"] == scenario_id for item in decision["scenario_refs"]
        ):
            continue
        if lower is not None and decision["decision_at"] < lower:
            continue
        if upper is not None and decision["decision_at"] > upper:
            continue
        matches.append(decision)
    matches.sort(key=lambda item: (item["decision_at"], item["decision_id"]), reverse=True)
    selected = matches[:limit]
    return {
        "schema_version": "decision-memory-query/0.1.0",
        "query": {
            "instrument": normalized_instrument,
            "decision_type": decision_type,
            "scenario_id": scenario_id,
            "start_at": lower,
            "end_at": upper,
            "limit": limit,
            "match_mode": "EXACT_RELATIONAL_FILTERS_NO_SIMILARITY_RANKING",
        },
        "result_count": len(selected),
        "total_matches_before_limit": len(matches),
        "decisions": selected,
        "limitations": [
            "Decision records document an assessment; they do not prove an order or execution.",
            "External authorization is observational metadata and does not grant system permission.",
        ],
    }


def search_no_trade_sessions(
    root: str | Path,
    *,
    instrument: str,
    execution_verification: str | None = None,
    start_at: str | None = None,
    end_at: str | None = None,
    limit: int = 100,
    forecast_root: str | Path | None = None,
) -> dict:
    """Retrieve declared no-trade sessions by exact filters and interval overlap."""
    normalized_instrument = _nonempty(instrument, "instrument").upper()
    if execution_verification is not None and (
        not isinstance(execution_verification, str)
        or execution_verification not in _EXECUTION_VERIFICATION
    ):
        raise DecisionMemoryError("Unsupported execution_verification filter")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise DecisionMemoryError("limit must be an integer between 1 and 1000")
    lower = _timestamp(start_at, "start_at") if start_at is not None else None
    upper = _timestamp(end_at, "end_at") if end_at is not None else None
    if lower is not None and upper is not None and upper < lower:
        raise DecisionMemoryError("end_at cannot precede start_at")

    matches = []
    for session in list_no_trade_sessions(
        root, instrument=normalized_instrument, forecast_root=forecast_root
    ):
        if execution_verification is not None and (
            session["execution_verification"]["status"] != execution_verification
        ):
            continue
        if lower is not None and session["session_end_at"] < lower:
            continue
        if upper is not None and session["session_start_at"] > upper:
            continue
        matches.append(session)
    matches.sort(
        key=lambda item: (item["session_end_at"], item["session_id"]), reverse=True
    )
    selected = matches[:limit]
    return {
        "schema_version": "no-trade-session-query/0.1.0",
        "query": {
            "instrument": normalized_instrument,
            "execution_verification": execution_verification,
            "start_at": lower,
            "end_at": upper,
            "limit": limit,
            "match_mode": "EXACT_RELATIONAL_FILTERS_NO_SIMILARITY_RANKING",
        },
        "result_count": len(selected),
        "total_matches_before_limit": len(matches),
        "sessions": selected,
        "limitations": [
            "NO_TRADE_DECLARED is a recorded session declaration, not proof of zero external executions.",
            "NOT_VERIFIED sessions remain unverified; no missing data is interpreted as zero.",
        ],
    }

def link_decisions_to_episode(
    root: str | Path,
    episode: dict,
    *,
    forecast_root: str | Path | None = None,
) -> dict:
    """Return exact Decision Memory links for one replay episode without mutating it."""
    if not isinstance(episode, dict):
        raise DecisionMemoryError("episode must be an object")
    episode_id = _id(episode.get("episode_id"), "episode.episode_id")
    instrument = _nonempty(episode.get("instrument"), "episode.instrument").upper()
    scenario_id = _id(episode.get("scenario_id"), "episode.scenario_id")
    replay_id = _id(episode.get("source_replay_id"), "episode.source_replay_id")
    interval = episode.get("replay_cutoff_interval")
    if not isinstance(interval, dict):
        raise DecisionMemoryError("episode.replay_cutoff_interval is required")
    start_at = _timestamp(interval.get("start_at"), "episode.start_at")
    end_at = _timestamp(interval.get("end_at"), "episode.end_at")
    if end_at < start_at:
        raise DecisionMemoryError("episode replay cutoff interval is inverted")

    decisions = list_decisions(
        root, instrument=instrument, forecast_root=forecast_root
    )
    linked = [
        decision for decision in decisions
        if decision["context_refs"].get("replay_id") == replay_id
        and any(
            item["scenario_id"] == scenario_id
            for item in decision["scenario_refs"]
        )
        and start_at <= decision["decision_at"] <= end_at
    ]
    linked_ids = {item["decision_id"] for item in linked}
    forecast_ids = sorted({
        reference["forecast_id"]
        for decision in linked
        for reference in decision["forecast_refs"]
    })
    from .forecast_ledger import load_forecast, load_outcomes

    forecast_records = []
    for forecast_id in forecast_ids:
        forecast = load_forecast(
            forecast_root if forecast_root is not None else root, forecast_id
        )
        outcomes = load_outcomes(
            forecast_root if forecast_root is not None else root, forecast_id
        )
        forecast_records.append({
            "forecast": forecast,
            "outcomes": outcomes,
        })
    sessions = list_no_trade_sessions(
        root, instrument=instrument, forecast_root=forecast_root
    )
    linked_sessions = [
        session for session in sessions
        if linked_ids.intersection(session["decision_ids"])
        and session["session_start_at"] <= end_at
        and session["session_end_at"] >= start_at
    ]
    linked.sort(key=lambda item: (item["decision_at"], item["decision_id"]))
    linked_sessions.sort(
        key=lambda item: (item["session_end_at"], item["session_id"])
    )
    return {
        "schema_version": "episode-decision-linkage/0.1.0",
        "episode_id": episode_id,
        "source_replay_id": replay_id,
        "status": "LINKED" if linked else "NOT_RECORDED",
        "match_policy": (
            "Exact source_replay_id + scenario_id + instrument + decision_at within "
            "the replay cutoff interval; no fuzzy or inferred linkage."
        ),
        "decision_count": len(linked),
        "decisions": linked,
        "forecast_linkage": {
            "status": "LINKED" if forecast_records else "NOT_REFERENCED",
            "forecast_count": len(forecast_records),
            "outcome_count": sum(len(item["outcomes"]) for item in forecast_records),
            "records": forecast_records,
        },
        "no_trade_session_count": len(linked_sessions),
        "no_trade_sessions": linked_sessions,
        "limitations": [
            "No matching record means NOT_RECORDED, not proof that no decision occurred.",
            "Linked no-trade sessions retain their own execution verification status.",
            "This is a query-time view; the immutable replay report is not modified.",
        ],
    }


def build_decision_from_risk_review(*, decision_id: str, instrument: str, decision_at: str, recorded_at: str, information_cutoff: str, actor: dict, rationale: str, risk_review: dict, scenario_refs: list | None = None, forecast_refs: list | None = None, analysis_refs: list | None = None, evidence_refs: list | None = None, context_refs: dict | None = None, disagreements: dict | None = None) -> dict:
    """Build a validated Decision Memory payload from a risk review; never authorizes execution."""
    if not isinstance(risk_review, dict):
        raise DecisionMemoryError("risk_review must be an object")
    summary = risk_review.get("risk_review_summary")
    if not isinstance(summary, dict):
        raise DecisionMemoryError("risk review summary is required")
    envelope_validation = risk_review.get("envelope_validation")
    blocked = (risk_review.get("classification") != "PASS_FOR_RISK_REVIEW" or summary.get("classification") != "PASS_FOR_RISK_REVIEW" or bool(summary.get("blocked_components")) or risk_review.get("execution_authorized") is not False or summary.get("execution_authorized") is not False or not isinstance(envelope_validation, dict) or envelope_validation.get("status") != "VALID_REVIEW_ENVELOPE" or envelope_validation.get("execution_authorized") is not False)
    payload = dict(risk_review)
    try:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False, default=str).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise DecisionMemoryError(f"Risk review payload cannot be fingerprinted: {exc}") from exc
    risk_ref = "risk-review-" + hashlib.sha256(canonical).hexdigest()[:32]
    risk_assessment = {"status": "BLOCKED" if blocked else "ASSESSED", "risk_review_ref": risk_ref, "classification": risk_review.get("classification"), "summary": summary, "review_envelope_validation": risk_review.get("envelope_validation"), "source_risk_review_payload": payload, "execution_authorized": False}
    record = {"schema_version": DECISION_SCHEMA_VERSION, "decision_id": decision_id, "instrument": instrument, "decision_at": decision_at, "recorded_at": recorded_at, "information_cutoff": information_cutoff, "decision_type": "DEFER" if blocked else "TRADE_CANDIDATE", "actor": actor, "rationale": rationale if not blocked else rationale + " Risk review is BLOCKED; candidate deferred.", "scenario_refs": scenario_refs or [], "forecast_refs": forecast_refs or [], "analysis_refs": analysis_refs or [], "evidence_refs": evidence_refs or [], "disagreements": disagreements or {}, "risk_assessment": risk_assessment, "authorization": {"status": "NOT_REQUESTED"}, "context_refs": {**(context_refs or {}), "risk_review_ref": risk_ref}, "limitations": ["The complete source risk review payload is retained inside this immutable decision record for auditability."]}
    return validate_decision(record)


def record_risk_review_decision(root: str | Path, *, forecast_root: str | Path | None = None, **decision_kwargs) -> dict:
    """Build and persist a Decision Memory record from a risk review in one guarded call."""
    record = build_decision_from_risk_review(**decision_kwargs)
    path = record_decision(root, record, forecast_root=forecast_root)
    persisted = load_decision(root, record["decision_id"], forecast_root=forecast_root)
    return {"status":"RECORDED_AND_READ_BACK","decision_id":persisted["decision_id"],"decision_type":persisted["decision_type"],"risk_status":persisted["risk_assessment"]["status"],"execution_status":persisted["execution_status"],"authorization_status":persisted["authorization"]["status"],"path":str(path),"record":persisted}
