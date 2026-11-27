"""Fail-closed structural and point-in-time validation for candidate-risk bundles."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone


REQUIRED = (
    "account",
    "instrument",
    "policy",
    "proposal",
    "exposure_snapshot",
    "exposure_policy",
)


def _utc(value):
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _validate_snapshot_envelope(component, envelope, expected_schema, cutoff):
    reasons = []
    if envelope is None:
        return ["RISK_SNAPSHOT_ENVELOPE_MISSING:" + component]
    if getattr(envelope, "schema_name", None) != expected_schema:
        reasons.append("RISK_SNAPSHOT_SCHEMA_MISMATCH:" + component)
    if getattr(envelope, "schema_version", None) != 1:
        reasons.append("RISK_SNAPSHOT_SCHEMA_VERSION_UNSUPPORTED:" + component)
    if not isinstance(getattr(envelope, "snapshot_id", None), str) or not envelope.snapshot_id.strip():
        reasons.append("RISK_SNAPSHOT_ID_MISSING:" + component)
    for field in ("source", "source_api", "account_scope", "normalizer_version"):
        value = getattr(envelope, field, None)
        if not isinstance(value, str) or not value.strip():
            reasons.append("RISK_SNAPSHOT_ENVELOPE_FIELD_MISSING:" + component + ":" + field)
    if not isinstance(getattr(envelope, "broker", None), str) or not envelope.broker.strip():
        reasons.append("RISK_SNAPSHOT_BROKER_MISSING:" + component)
    if not isinstance(getattr(envelope, "server", None), str) or not envelope.server.strip():
        reasons.append("RISK_SNAPSHOT_SERVER_MISSING:" + component)
    if getattr(envelope, "quality_status", None) != "VALID":
        reasons.append("RISK_SNAPSHOT_NOT_VALID:" + component)
    if getattr(envelope, "freshness_status", None) != "FRESH":
        reasons.append("RISK_SNAPSHOT_NOT_FRESH:" + component)
    missing_fields = getattr(envelope, "missing_fields", None)
    if not isinstance(missing_fields, (tuple, list)) or missing_fields:
        reasons.append("RISK_SNAPSHOT_MISSING_FIELDS:" + component)

    try:
        observed_at = _utc(getattr(envelope, "observed_at", None))
        received_at = _utc(getattr(envelope, "received_at", None))
        if observed_at > received_at:
            reasons.append("RISK_SNAPSHOT_RECEIVED_BEFORE_OBSERVATION:" + component)
        if received_at > cutoff:
            reasons.append("RISK_SNAPSHOT_RECEIVED_AFTER_DECISION_CUTOFF:" + component)
    except (TypeError, ValueError, OverflowError):
        reasons.append("RISK_SNAPSHOT_TIMESTAMP_INVALID:" + component)

    source_time = getattr(envelope, "source_time", None)
    if source_time is not None:
        try:
            if _utc(source_time) > _utc(getattr(envelope, "received_at", None)):
                reasons.append("RISK_SNAPSHOT_SOURCE_TIME_AFTER_RECEIPT:" + component)
        except (TypeError, ValueError, OverflowError):
            reasons.append("RISK_SNAPSHOT_SOURCE_TIME_INVALID:" + component)
    return reasons


def validate_candidate_risk_input_bundle(inputs, *, as_of=None, instrument=None):
    if not isinstance(inputs, Mapping):
        return {
            "status": "BLOCKED",
            "reason_codes": ["RISK_INPUTS_NOT_SUPPLIED"],
            "missing": list(REQUIRED),
            "execution_authorized": False,
        }
    missing = [key for key in REQUIRED if key not in inputs or inputs[key] is None]
    if missing:
        return {
            "status": "BLOCKED",
            "reason_codes": sorted("RISK_INPUT_MISSING:" + key for key in missing),
            "missing": missing,
            "execution_authorized": False,
        }

    from .risk_snapshots import AccountSnapshot, InstrumentRiskSnapshot, OpenPositionExposureSnapshot
    from .risk_engine import RiskPolicy, TradeProposal
    from .risk_portfolio_guard import PortfolioExposurePolicy

    expected = {
        "account": AccountSnapshot,
        "instrument": InstrumentRiskSnapshot,
        "policy": RiskPolicy,
        "proposal": TradeProposal,
        "exposure_snapshot": OpenPositionExposureSnapshot,
        "exposure_policy": PortfolioExposurePolicy,
    }
    invalid_types = [
        "RISK_INPUT_TYPE_MISMATCH:" + key
        for key, expected_type in expected.items()
        if not isinstance(inputs[key], expected_type)
    ]
    if invalid_types:
        return {
            "status": "BLOCKED",
            "reason_codes": sorted(invalid_types),
            "missing": [],
            "execution_authorized": False,
        }

    reasons = []
    try:
        cutoff = _utc(as_of)
    except (TypeError, ValueError, OverflowError):
        cutoff = None
        reasons.append("RISK_DECISION_CUTOFF_MISSING_OR_INVALID")

    snapshot_checks = {}
    if cutoff is not None:
        envelopes = {
            "account": (inputs["account"].envelope, "AccountSnapshot"),
            "instrument": (inputs["instrument"].envelope, "InstrumentRiskSnapshot"),
            "exposure_snapshot": (inputs["exposure_snapshot"].envelope, "OpenPositionExposureSnapshot"),
        }
        for component, (envelope, schema_name) in envelopes.items():
            component_reasons = _validate_snapshot_envelope(component, envelope, schema_name, cutoff)
            snapshot_checks[component] = {
                "status": "BLOCKED" if component_reasons else "PASS",
                "reason_codes": component_reasons,
            }
            reasons.extend(component_reasons)
    else:
        for component in ("account", "instrument", "exposure_snapshot"):
            snapshot_checks[component] = {
                "status": "NOT_EVALUATED",
                "reason_codes": ["RISK_DECISION_CUTOFF_MISSING_OR_INVALID"],
            }

    account_envelope = inputs["account"].envelope
    instrument_envelope = inputs["instrument"].envelope
    exposure_envelope = inputs["exposure_snapshot"].envelope
    identities = {
        (
            getattr(envelope, "broker", None),
            getattr(envelope, "server", None),
            getattr(envelope, "account_scope", None),
        )
        for envelope in (account_envelope, instrument_envelope, exposure_envelope)
    }
    if len(identities) != 1:
        reasons.append("RISK_SNAPSHOT_ACCOUNT_IDENTITY_MISMATCH")

    account_scope = getattr(account_envelope, "account_scope", None)
    if inputs["policy"].account_scope != account_scope:
        reasons.append("RISK_POLICY_ACCOUNT_SCOPE_MISMATCH")

    proposal = inputs["proposal"]
    instrument_snapshot = inputs["instrument"]
    normalized_proposal_symbol = str(proposal.symbol).strip().upper()
    normalized_snapshot_symbol = str(instrument_snapshot.symbol).strip().upper()
    if not normalized_proposal_symbol or normalized_proposal_symbol != normalized_snapshot_symbol:
        reasons.append("RISK_PROPOSAL_INSTRUMENT_MISMATCH")
    if instrument is not None:
        if not isinstance(instrument, str) or normalized_proposal_symbol != instrument.strip().upper():
            reasons.append("RISK_DECISION_INSTRUMENT_MISMATCH")

    exposure = inputs["exposure_snapshot"]
    if exposure.query_status != "SUCCESS" or exposure.coverage != "COMPLETE":
        reasons.append("RISK_POSITION_SNAPSHOT_NOT_COMPLETE")
    if not isinstance(exposure.positions, tuple):
        reasons.append("RISK_POSITION_COLLECTION_NOT_IMMUTABLE")
    elif exposure.positions_count != len(exposure.positions):
        reasons.append("RISK_POSITION_COUNT_MISMATCH")

    try:
        proposed_at = _utc(proposal.proposed_at)
        if cutoff is not None and proposed_at > cutoff:
            reasons.append("RISK_PROPOSAL_AFTER_DECISION_CUTOFF")
    except (TypeError, ValueError, OverflowError):
        reasons.append("RISK_PROPOSAL_TIMESTAMP_INVALID")

    return {
        "status": "BLOCKED" if reasons else "STRUCTURAL_PASS",
        "reason_codes": sorted(set(reasons)),
        "missing": [],
        "snapshot_checks": snapshot_checks,
        "decision_cutoff": cutoff.isoformat().replace("+00:00", "Z") if cutoff else None,
        "execution_authorized": False,
        "limitations": [
            "Snapshot freshness labels are required but numeric freshness limits remain the responsibility of the approved acquisition policy.",
            "Observed and received snapshot timestamps must be available by the historical decision cutoff.",
            "This validates input structure and causal availability; the deterministic risk pipeline performs the actual calculations.",
        ],
    }
