"""Point-in-time descriptive attribution of persisted decision evidence by methodology/source family."""
from __future__ import annotations
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone


SCHEMA = "decision-methodology-attribution/0.2.0"


def _utc(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a timezone-aware ISO timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _hash(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def attribute_decision_methodologies(decisions, evidence_records, *, as_of):
    if not isinstance(decisions, list) or not isinstance(evidence_records, list):
        raise ValueError("list inputs required")
    cutoff = _utc(as_of, "as_of")
    eligible_decisions = {}
    skipped_decisions = []
    for decision in decisions:
        if not isinstance(decision, dict):
            continue
        decision_id = str(decision.get("decision_id", ""))
        try:
            decision_at = _utc(decision.get("decision_at") or decision.get("as_of"), "decision_at")
        except (TypeError, ValueError):
            skipped_decisions.append({"decision_id": decision_id or None, "reason": "INVALID_DECISION_TIMESTAMP"})
            continue
        if decision_at > cutoff:
            skipped_decisions.append({"decision_id": decision_id or None, "reason": "DECISION_AFTER_CUTOFF"})
            continue
        if decision_id:
            eligible_decisions[decision_id] = decision

    groups = defaultdict(list)
    skipped_evidence = []
    for evidence in evidence_records:
        if not isinstance(evidence, dict):
            continue
        decision_id = str(evidence.get("decision_id", ""))
        if decision_id not in eligible_decisions:
            continue
        available = evidence.get("available_at")
        try:
            available_at = _utc(available, "evidence.available_at")
        except (TypeError, ValueError):
            skipped_evidence.append({"decision_id": decision_id, "evidence_id": evidence.get("evidence_id"), "reason": "INVALID_EVIDENCE_TIMESTAMP"})
            continue
        if available_at > cutoff or available_at > _utc(eligible_decisions[decision_id].get("information_cutoff") or eligible_decisions[decision_id].get("decision_at"), "decision cutoff"):
            skipped_evidence.append({"decision_id": decision_id, "evidence_id": evidence.get("evidence_id"), "reason": "EVIDENCE_AFTER_DECISION_CUTOFF"})
            continue

        methodology = str(evidence.get("methodology") or "METHODOLOGY_UNSPECIFIED")
        family = str(evidence.get("source_group") or evidence.get("source_type") or "SOURCE_UNSPECIFIED")
        key = (decision_id, methodology, family)
        groups[key].append({
            "evidence_id": evidence.get("evidence_id") or evidence.get("ref_id"),
            "bias": evidence.get("bias"),
            "strength": evidence.get("strength"),
            "available_at": available_at.isoformat(),
            "record_digest": _hash(evidence),
        })

    records = []
    for (decision_id, methodology, family), items in sorted(groups.items()):
        decision = eligible_decisions[decision_id]
        selected = decision.get("selected_scenario_id")
        if not selected:
            selected = next((
                item.get("scenario_id")
                for item in decision.get("scenario_refs", [])
                if isinstance(item, dict) and item.get("status") == "SELECTED_CONDITIONAL"
            ), None)
        records.append({
            "decision_id": decision_id,
            "decision_classification": decision.get("decision_source_classification") or decision.get("decision_type") or decision.get("classification"),
            "selected_scenario_id": selected,
            "methodology": methodology,
            "source_family": family,
            "evidence_count": len(items),
            "bias_counts": {
                bias: sum(1 for item in items if item.get("bias") == bias)
                for bias in sorted({item.get("bias") for item in items})
            },
            "evidence": items,
        })

    payload = {
        "schema_version": SCHEMA,
        "as_of": cutoff.isoformat(),
        "decision_count": len(eligible_decisions),
        "group_count": len(records),
        "records": records,
        "skipped_decisions": skipped_decisions,
        "skipped_evidence": skipped_evidence,
        "interpretation": "EVIDENCE_PRESENCE_NOT_CAUSAL_CONTRIBUTION",
        "limitations": [
            "Attribution records which methodology/source labels were attached to a decision; it does not prove influence, validity or efficacy.",
            "Only decision and evidence timestamps at or before the decision information cutoff are eligible.",
            "Source-family groupings may be inconsistent or incomplete.",
            "No outcome/performance inference, probabilities, risk or execution permissions.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    payload["attribution_hash"] = _hash(payload)
    return payload
