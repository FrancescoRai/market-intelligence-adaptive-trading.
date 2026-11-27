"""Point-in-time descriptive attribution of persisted decision evidence by methodology/source family."""
from __future__ import annotations
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone


SCHEMA = "decision-methodology-attribution/0.3.0"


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


def attribute_decision_methodologies(decisions, evidence_records, *, as_of, decision_outcomes=None):
    if not isinstance(decisions, list) or not isinstance(evidence_records, list):
        raise ValueError("list inputs required")
    if decision_outcomes is not None and not isinstance(decision_outcomes, list):
        raise ValueError("decision_outcomes must be a list when supplied")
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

    outcomes_by_decision = defaultdict(list)
    skipped_outcomes = []
    for outcome in decision_outcomes or []:
        if not isinstance(outcome, dict):
            continue
        decision_id = str(outcome.get("decision_id", ""))
        if decision_id not in eligible_decisions:
            continue
        status = outcome.get("status")
        if status == "MATURE":
            try:
                observed_at = _utc(outcome.get("observed_at"), "outcome.observed_at")
            except (TypeError, ValueError):
                skipped_outcomes.append({"decision_id": decision_id, "reason": "INVALID_OUTCOME_TIMESTAMP"})
                continue
            if observed_at > cutoff:
                skipped_outcomes.append({"decision_id": decision_id, "reason": "OUTCOME_AFTER_CUTOFF"})
                continue
        elif status != "IMMATURE":
            continue
        outcomes_by_decision[decision_id].append({
            "status": status,
            "horizon_bars": outcome.get("horizon_bars"),
            "alignment": outcome.get("alignment") if isinstance(outcome.get("alignment"), bool) else None,
            "directional_change_pct": outcome.get("directional_change_pct"),
            "observed_at": outcome.get("observed_at"),
        })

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
        decision_outcomes_for_id = outcomes_by_decision.get(decision_id, [])
        mature_outcomes = [item for item in decision_outcomes_for_id if item.get("status") == "MATURE"]
        immature_outcomes = [item for item in decision_outcomes_for_id if item.get("status") == "IMMATURE"]
        directional_outcomes = [item for item in mature_outcomes if isinstance(item.get("alignment"), bool)]
        aligned_outcomes = sum(1 for item in directional_outcomes if item.get("alignment") is True)
        outcome_association = {
            "status": "AVAILABLE" if mature_outcomes else "PENDING" if immature_outcomes else "NOT_AVAILABLE",
            "mature_observation_count": len(mature_outcomes),
            "immature_observation_count": len(immature_outcomes),
            "directionally_classified_count": len(directional_outcomes),
            "aligned_count": aligned_outcomes,
            "opposed_count": sum(1 for item in directional_outcomes if item.get("alignment") is False),
            "alignment_rate": aligned_outcomes / len(directional_outcomes) if directional_outcomes else None,
            "horizon_bars": sorted({item.get("horizon_bars") for item in decision_outcomes_for_id if isinstance(item.get("horizon_bars"), int)}),
            "observations": decision_outcomes_for_id,
            "interpretation": "DECISION_OUTCOME_ASSOCIATION_ONLY",
        }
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
            "outcome_association": outcome_association,
        })

    payload = {
        "schema_version": SCHEMA,
        "as_of": cutoff.isoformat(),
        "decision_count": len(eligible_decisions),
        "group_count": len(records),
        "records": records,
        "skipped_decisions": skipped_decisions,
        "skipped_evidence": skipped_evidence,
        "skipped_outcomes": skipped_outcomes,
        "interpretation": "METHODOLOGY_EVIDENCE_AND_DECISION_OUTCOME_ASSOCIATION_NOT_CAUSAL_CONTRIBUTION",
        "limitations": [
            "Attribution records which methodology/source labels were attached to a decision; it does not prove influence, validity or efficacy.",
            "Only decision and evidence timestamps at or before the decision information cutoff are eligible.",
            "Source-family groupings may be inconsistent or incomplete.",
            "Decision outcomes are joined by decision_id; the observed market move is not attributable to any one evidence item or methodology.",
            "The same decision outcome can appear for multiple methodology/source groups from the same decision; this is descriptive co-occurrence only.",
            "No profitability, expectancy, calibrated probability or causal methodology edge is inferred.",
            "No execution permission is produced.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    payload["attribution_hash"] = _hash(payload)
    return payload
