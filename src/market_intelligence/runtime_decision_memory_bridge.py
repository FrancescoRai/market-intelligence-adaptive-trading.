"""Persist risk-constrained runtime shadow assessments into immutable Decision Memory."""
from __future__ import annotations
import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from .decision_memory import (
    record_decision, record_decision_revision, load_decision, validate_decision,
    DecisionMemoryConflict,
)



def _persistable_methodology_evidence(records, *, decision_id, cutoff):
    """Retain source-grounded methodology evidence that was available by decision time."""
    if not isinstance(records, list):
        return []
    try:
        cutoff_time = datetime.fromisoformat(str(cutoff).replace("Z", "+00:00"))
        if cutoff_time.tzinfo is None or cutoff_time.utcoffset() is None:
            return []
        cutoff_time = cutoff_time.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return []

    allowed_fields = (
        "methodology", "type", "source", "source_group", "source_type",
        "bias", "strength", "document_id", "page_start", "page_end",
        "source_quote_hash", "description",
    )
    refs = []
    seen = set()
    for item in records:
        if not isinstance(item, dict):
            continue
        evidence_id = item.get("evidence_id")
        if not isinstance(evidence_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", evidence_id):
            continue
        if evidence_id in seen:
            continue
        try:
            available = datetime.fromisoformat(str(item.get("available_at")).replace("Z", "+00:00"))
            if available.tzinfo is None or available.utcoffset() is None:
                continue
            available = available.astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
        if available > cutoff_time:
            continue
        reference = {
            "ref_id": evidence_id,
            "evidence_id": evidence_id,
            "decision_id": decision_id,
            "available_at": available.isoformat().replace("+00:00", "Z"),
        }
        for field in allowed_fields:
            value = item.get(field)
            if value is None or isinstance(value, (str, int, bool)):
                if value is not None:
                    reference[field] = value
            elif isinstance(value, float) and math.isfinite(value):
                reference[field] = value
        try:
            json.dumps(reference, sort_keys=True, ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            continue
        refs.append(reference)
        seen.add(evidence_id)
    return refs

def _risk_observation(risk_review, market_classification):
    if not isinstance(risk_review, dict):
        blocked = market_classification == "TRADE_CANDIDATE"
        return {
            "status": "BLOCKED" if blocked else "NOT_ASSESSED",
            "risk_review_ref": None,
            "runtime_status": "NOT_SUPPLIED",
            "reason_codes": ["RISK_REVIEW_NOT_SUPPLIED"] if blocked else [],
            "execution_authorized": False,
        }, blocked

    raw = risk_review.get("risk_review")
    adapted = risk_review.get("bridge")
    summary = raw.get("risk_review_summary") if isinstance(raw, dict) else None
    inner_bridge = adapted.get("bridge") if isinstance(adapted, dict) else None
    completeness = adapted.get("risk_completeness_review") if isinstance(adapted, dict) else None
    passed = (
        market_classification == "TRADE_CANDIDATE"
        and risk_review.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and risk_review.get("execution_authorized") is False
        and risk_review.get("order_submission_allowed") is False
        and isinstance(raw, dict)
        and raw.get("classification") == "PASS_FOR_RISK_REVIEW"
        and raw.get("execution_authorized") is False
        and isinstance(summary, dict)
        and summary.get("classification") == "PASS_FOR_RISK_REVIEW"
        and not summary.get("blocked_components")
        and isinstance(adapted, dict)
        and adapted.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and isinstance(completeness, dict)
        and completeness.get("status") == "PASS"
        and adapted.get("execution_authorized") is False
        and isinstance(inner_bridge, dict)
        and inner_bridge.get("status") == "PASS_FOR_SHADOW_REVIEW"
        and inner_bridge.get("execution_authorized") is False
        and inner_bridge.get("order_submission_allowed") is False
    )
    not_requested_after_abstention = (
        market_classification == "TRADE_CANDIDATE"
        and risk_review.get("status") == "NOT_APPLICABLE"
        and "DECISION_NOT_TRADE_CANDIDATE" in risk_review.get("reason_codes", [])
    )
    blocked = market_classification == "TRADE_CANDIDATE" and not passed and not not_requested_after_abstention
    payload = {
        "runtime_status": risk_review.get("status"),
        "reason_codes": sorted(str(x) for x in risk_review.get("reason_codes", []) if x is not None),
        "risk_classification": raw.get("classification") if isinstance(raw, dict) else None,
        "risk_summary_classification": summary.get("classification") if isinstance(summary, dict) else None,
        "risk_component_statuses": summary.get("component_statuses", {}) if isinstance(summary, dict) else {},
        "configured_optional_controls": summary.get("configured_optional_controls", []) if isinstance(summary, dict) else [],
        "blocked_components": summary.get("blocked_components", []) if isinstance(summary, dict) else [],
        "bridge_status": adapted.get("status") if isinstance(adapted, dict) else None,
        "bridge_blockers": adapted.get("adapter_blockers", []) if isinstance(adapted, dict) else [],
        "risk_completeness_status": completeness.get("status") if isinstance(completeness, dict) else "NOT_SUPPLIED",
        "risk_completeness_missing_or_blocked": completeness.get("missing_or_blocked", []) if isinstance(completeness, dict) else [],
        "adapter_blockers": adapted.get("adapter_blockers", []) if isinstance(adapted, dict) else [],
        "risk_envelope_status": raw.get("envelope_validation", {}).get("status") if isinstance(raw, dict) and isinstance(raw.get("envelope_validation"), dict) else None,
        "execution_authorized": False,
    }
    reference = "risk-review-" + hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()
    observation = {
        "status": "ASSESSED" if passed else "BLOCKED" if blocked else "NOT_ASSESSED",
        "risk_review_ref": reference,
        **payload,
    }
    return observation, blocked


def persist_shadow_assessment(
    root,
    assessment: dict,
    *,
    scenario_bundle: dict,
    context: dict,
    evidence: dict,
    forecasts: dict | None = None,
    risk_review: dict | None = None,
    methodology_evidence: list | None = None,
    persisted_forecast_records: list | None = None,
    forecast_root: str | Path | None = None,
):
    if not all(isinstance(x, dict) for x in (assessment, scenario_bundle, context, evidence)):
        raise ValueError("all inputs must be objects")
    classification = assessment.get("classification")
    abstention = assessment.get("abstention_guard") if isinstance(assessment.get("abstention_guard"), dict) else {}
    source_classification = assessment.get("market_classification") or abstention.get("original_classification") or classification
    mapping = {
        "TRADE_CANDIDATE": "TRADE_CANDIDATE",
        "NO_TRADE": "NO_TRADE",
        "DEFER": "DEFER",
        "BLOCKED": "DEFER",
        "WATCH": "DEFER",
        "REVIEW": "DEFER",
    }
    if classification not in mapping:
        raise ValueError("unsupported shadow classification")
    cutoff = assessment.get("as_of")
    decision_id = assessment.get("decision_id")
    if not isinstance(cutoff, str) or not isinstance(decision_id, str):
        raise ValueError("decision cutoff/id missing")
    try:
        cutoff_time = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
        if cutoff_time.tzinfo is None or cutoff_time.utcoffset() is None:
            raise ValueError("timezone-aware cutoff required")
        cutoff_time = cutoff_time.astimezone(timezone.utc)
        cutoff = cutoff_time.isoformat().replace("+00:00", "Z")
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("decision cutoff must be timezone-aware ISO-8601") from exc

    risk_assessment, risk_blocked = _risk_observation(risk_review, source_classification)
    persisted_type = "DEFER" if risk_blocked or classification == "DEFER" else mapping[classification]
    scenario_refs = []
    selected = assessment.get("market_selected_scenario_id") or assessment.get("original_selected_scenario_id") or assessment.get("selected_scenario_id")
    selected_candidate = next(
        (x for x in scenario_bundle.get("candidates", [])
         if isinstance(x, dict) and x.get("scenario_id") == selected),
        None,
    ) if selected else None
    if selected:
        if selected_candidate:
            selection_status = "SELECTED_CONDITIONAL"
            if classification != source_classification:
                admission = assessment.get("admission_assessment", {})
                selection_status = "NOT_ADMITTED_GATE_BLOCKED" if isinstance(admission, dict) and admission.get("status") != "REVIEW_ONLY_READY" else "NOT_ADMITTED_ABSTENTION"
        else:
            selection_status = "SELECTED_REFERENCE_MISSING"
        scenario_refs = [{"scenario_id": selected, "status": selection_status}]
        if isinstance(selected_candidate, dict):
            scenario_refs[0]["timeframe"] = selected_candidate.get("timeframe")
    elif source_classification == "NO_TRADE":
        scenario_refs = [
            {"scenario_id": s["scenario_id"], "status": "NOT_SELECTED"}
            for s in scenario_bundle.get("candidates", [])
            if isinstance(s, dict) and isinstance(s.get("scenario_id"), str)
        ]

    # Conditional ATR envelopes are not Forecast Ledger records. Keep them as
    # cutoff-validated analysis references; never create typed ledger references
    # that Decision Memory would attempt to dereference as persisted forecasts.
    forecast_refs = []
    for persisted in persisted_forecast_records if isinstance(persisted_forecast_records,list) else []:
        if not isinstance(persisted,dict) or persisted.get("record_type")!="FORECAST":
            continue
        if persisted.get("scenario_id")!=selected or persisted.get("timeframe")!=(selected_candidate.get("timeframe") if isinstance(selected_candidate,dict) else None):
            continue
        forecast_id=persisted.get("forecast_id")
        if isinstance(forecast_id,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}",forecast_id):
            forecast_refs.append({"forecast_id":forecast_id,"timeframe":selected_candidate.get("timeframe"),"scenario_id":selected})
    analysis_refs = []
    if selected and isinstance(selected_candidate, dict) and isinstance(forecasts, dict):
        timeframe = selected_candidate.get("timeframe")
        try:
            cutoff_time = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
            if cutoff_time.tzinfo is None or cutoff_time.utcoffset() is None:
                raise ValueError("timezone required")
            cutoff_time = cutoff_time.astimezone(timezone.utc)
        except (TypeError, ValueError):
            cutoff_time = None
        if isinstance(timeframe, str) and timeframe.strip() and cutoff_time is not None:
            seen_analysis_refs = set()
            for forecast in forecasts.get("forecasts", []):
                if not isinstance(forecast, dict) or forecast.get("timeframe") != timeframe:
                    continue
                forecast_id = forecast.get("forecast_id")
                if not isinstance(forecast_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", forecast_id) or forecast_id in seen_analysis_refs:
                    continue
                try:
                    issued_at = datetime.fromisoformat(str(forecast.get("issued_at", "")).replace("Z", "+00:00"))
                    available_at = datetime.fromisoformat(str(forecast.get("available_at", "")).replace("Z", "+00:00"))
                    if issued_at.tzinfo is None or issued_at.utcoffset() is None or available_at.tzinfo is None or available_at.utcoffset() is None:
                        continue
                    issued_at = issued_at.astimezone(timezone.utc)
                    available_at = available_at.astimezone(timezone.utc)
                    if issued_at > cutoff_time or available_at > cutoff_time:
                        continue
                except (TypeError, ValueError):
                    continue
                analysis_refs.append({
                    "ref_id": forecast_id,
                    "available_at": available_at.isoformat().replace("+00:00", "Z"),
                    "reference_type": "DETERMINISTIC_CONDITIONAL_RANGE_ENVELOPE",
                    "issued_at": issued_at.isoformat().replace("+00:00", "Z"),
                    "source_available_at": forecast.get("source_available_at"),
                    "timeframe": timeframe,
                    "scenario_id": selected,
                    "probability": None,
                    "calibration_status": forecast.get("calibration_status", "NOT_CALIBRATED"),
                })
                seen_analysis_refs.add(forecast_id)

    # Capture only the reference observation demonstrably available by the decision cutoff.
    reference_price = assessment.get("reference_price")
    reference_available_at = assessment.get("reference_available_at")
    reference_bar_time = assessment.get("reference_bar_time")
    reference_row = None
    reference_candidates = []
    if isinstance(selected_candidate, dict):
        try:
            cutoff_value = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
            if cutoff_value.tzinfo is not None and cutoff_value.utcoffset() is not None:
                cutoff_value = cutoff_value.astimezone(timezone.utc)
                for candidate_evidence in selected_candidate.get("evidence", []):
                    if not isinstance(candidate_evidence, dict) or candidate_evidence.get("close") is None:
                        continue
                    try:
                        price_value = float(candidate_evidence.get("close"))
                        raw_available = candidate_evidence.get("available_at")
                        raw_bar_time = candidate_evidence.get("bar_time") or candidate_evidence.get("time")
                        available_value = datetime.fromisoformat(str(raw_available).replace("Z", "+00:00"))
                        bar_time_value = datetime.fromisoformat(str(raw_bar_time).replace("Z", "+00:00"))
                        if (math.isfinite(price_value) and price_value > 0
                                and available_value.tzinfo is not None and available_value.utcoffset() is not None
                                and bar_time_value.tzinfo is not None and bar_time_value.utcoffset() is not None):
                            available_value = available_value.astimezone(timezone.utc)
                            bar_time_value = bar_time_value.astimezone(timezone.utc)
                            if bar_time_value <= available_value <= cutoff_value:
                                reference_candidates.append((available_value, bar_time_value, price_value, candidate_evidence))
                    except (TypeError, ValueError, OverflowError):
                        continue
        except (TypeError, ValueError, OverflowError):
            reference_candidates = []
    if reference_candidates:
        reference_available_value, reference_bar_time_value, reference_price_value, reference_row = max(
            reference_candidates, key=lambda item: (item[0], item[1])
        )
        reference_price = reference_price_value
        reference_available_at = reference_available_value.isoformat().replace("+00:00", "Z")
        reference_bar_time = reference_bar_time_value.isoformat().replace("+00:00", "Z")
    else:
        try:
            numeric_reference = float(reference_price)
            available_value = datetime.fromisoformat(str(reference_available_at).replace("Z", "+00:00"))
            bar_time_value = datetime.fromisoformat(str(reference_bar_time).replace("Z", "+00:00"))
            cutoff_value = datetime.fromisoformat(cutoff.replace("Z", "+00:00"))
            if (not math.isfinite(numeric_reference) or numeric_reference <= 0
                    or available_value.tzinfo is None or available_value.utcoffset() is None
                    or bar_time_value.tzinfo is None or bar_time_value.utcoffset() is None
                    or cutoff_value.tzinfo is None or cutoff_value.utcoffset() is None
                    or bar_time_value.astimezone(timezone.utc) > available_value.astimezone(timezone.utc)
                    or available_value.astimezone(timezone.utc) > cutoff_value.astimezone(timezone.utc)):
                reference_price = None
                reference_available_at = None
                reference_bar_time = None
            else:
                reference_price = numeric_reference
                reference_available_at = available_value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
                reference_bar_time = bar_time_value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        except (TypeError, ValueError, OverflowError):
            reference_price = None
            reference_available_at = None
    decision_timeframe = selected_candidate.get("timeframe") if isinstance(selected_candidate, dict) else assessment.get("market_reference_timeframe")
    decision_regime = selected_candidate.get("regime") if isinstance(selected_candidate, dict) else assessment.get("market_reference_regime")
    # Abstentions and decisions without a selected scenario still need a
    # causal price/timeframe anchor for retrospective market observation.
    if reference_price is None or reference_available_at is None:
        timeframe_contexts = context.get("timeframes", {}) if isinstance(context.get("timeframes"), dict) else {}
        resolution_order = {"M1": 1, "M5": 2, "M15": 3, "M30": 4, "H1": 5, "H4": 6, "D1": 7, "W1": 8, "MN1": 9}
        requested = decision_timeframe if isinstance(decision_timeframe, str) and decision_timeframe in timeframe_contexts else None
        ordered_timeframes = ([requested] if requested else []) + [
            tf for tf in sorted(timeframe_contexts, key=lambda value: (resolution_order.get(str(value).upper(), 99), str(value)))
            if tf != requested
        ]
        cutoff_for_context = datetime.fromisoformat(cutoff.replace("Z", "+00:00")).astimezone(timezone.utc)
        for timeframe_key in ordered_timeframes:
            payload = timeframe_contexts.get(timeframe_key)
            rows = payload.get("features", []) if isinstance(payload, dict) else []
            candidates = []
            for row in rows if isinstance(rows, list) else []:
                if not isinstance(row, dict):
                    continue
                try:
                    price = float(row.get("close"))
                    available = datetime.fromisoformat(str(row.get("available_at") or row.get("feature_available_at")).replace("Z", "+00:00"))
                    bar_time = datetime.fromisoformat(str(row.get("time")).replace("Z", "+00:00"))
                    if (not math.isfinite(price) or price <= 0
                            or available.tzinfo is None or available.utcoffset() is None
                            or bar_time.tzinfo is None or bar_time.utcoffset() is None):
                        continue
                    available = available.astimezone(timezone.utc)
                    bar_time = bar_time.astimezone(timezone.utc)
                    if bar_time > available or available > cutoff_for_context:
                        continue
                    candidates.append((available, bar_time, price, row))
                except (TypeError, ValueError, OverflowError):
                    continue
            if candidates:
                available, bar_time, price, selected_row = max(candidates, key=lambda item: (item[0], item[1]))
                reference_price = price
                reference_available_at = available.isoformat().replace("+00:00", "Z")
                reference_bar_time = bar_time.isoformat().replace("+00:00", "Z")
                decision_timeframe = str(timeframe_key).upper()
                decision_regime = selected_row.get("regime") or payload.get("latest_regime") or decision_regime
                break

    rationale = assessment.get("rationale") or "Runtime shadow assessment persisted."
    admission = assessment.get("admission_assessment", {})
    admission_blockers = admission.get("blockers", []) if isinstance(admission, dict) else []
    if admission_blockers:
        rationale = f"{rationale} Candidate admission blocked by: {', '.join(str(x) for x in admission_blockers)}."
    if risk_blocked:
        reasons = risk_assessment.get("reason_codes", [])
        suffix = ", ".join(reasons) if reasons else "risk review did not pass"
        rationale = f"{rationale} Candidate deferred by deterministic risk review: {suffix}."
    elif risk_assessment.get("status") == "ASSESSED":
        rationale = f"{rationale} Independent risk review passed for shadow review only."

    record = {
        "decision_id": decision_id,
        "instrument": assessment.get("instrument") or context.get("instrument"),
        "decision_at": cutoff,
        "recorded_at": cutoff,
        "information_cutoff": cutoff,
        "decision_type": persisted_type,
        "decision_source_classification": source_classification,
        "direction": assessment.get("market_direction", assessment.get("original_direction", assessment.get("direction"))),
        "timeframe": decision_timeframe,
        "reference_price": reference_price,
        "reference_available_at": reference_available_at,
        "reference_bar_time": reference_bar_time,
        "regime": decision_regime,
        "actor": {"type": "SYSTEM", "id": "runtime-shadow-cycle"},
        "rationale": rationale,
        "scenario_refs": scenario_refs,
        "forecast_refs": forecast_refs,
        "analysis_refs": analysis_refs,
        "evidence_refs": _persistable_methodology_evidence(methodology_evidence, decision_id=decision_id, cutoff=cutoff),
        "disagreements": {
            "evidence_conflicts": evidence.get("conflicts", []),
            "blockers": assessment.get("blockers", []),
        },
        "risk_assessment": risk_assessment,
        "admission_assessment": admission if isinstance(admission, dict) else {},
        "authorization": {"status": "NOT_REQUESTED"},
        "context_refs": {
            "context_hash": context.get("bundle_hash"),
            "evidence_hash": evidence.get("evidence_hash"),
            "decision_hash": assessment.get("decision_hash"),
            "market_decision_hash": assessment.get("market_decision_hash"),
            "scenario_bundle_hash": scenario_bundle.get("bundle_hash"),
            "risk_review_ref": risk_assessment.get("risk_review_ref"),
        },
        "limitations": [
            "Persisted shadow classification is observational; no order is submitted or authorized.",
            "A risk-review PASS is only a deterministic shadow-review result, never execution permission.",
            "A blocked or missing candidate risk review is persisted as DEFER.",
            "Deterministic conditional range envelopes are stored as analysis references, not persisted Forecast Ledger records.",
            "Only explicit Forecast Ledger records may be placed in forecast_refs.",
        ],
    }
    try:
        path = record_decision(root, record, forecast_root=forecast_root)
        saved = load_decision(root, decision_id, forecast_root=forecast_root)
        return {
            "status": "RECORDED_AND_READ_BACK",
            "decision_id": saved["decision_id"],
            "decision_type": saved["decision_type"],
            "risk_status": saved["risk_assessment"]["status"],
            "path": str(path),
            "record": saved,
        }
    except DecisionMemoryConflict:
        # Preserve the immutable parent and append a separate revision event
        # containing the newly proposed assessment and the exact field delta.
        saved = load_decision(root, decision_id, forecast_root=forecast_root)
        proposed = validate_decision(record)
        canonical = lambda value: (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        previous_digest = hashlib.sha256(canonical(saved)).hexdigest()
        proposed_digest = hashlib.sha256(canonical(proposed)).hexdigest()
        changed_fields = sorted(
            key for key in set(saved) | set(proposed)
            if saved.get(key) != proposed.get(key)
        )
        revision_identity = hashlib.sha256(json.dumps({
            "decision_id": decision_id,
            "previous_payload_sha256": previous_digest,
            "proposed_payload_sha256": proposed_digest,
            "information_cutoff": cutoff,
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()[:32]
        revision = {
            "schema_version": "decision-revision/0.1.0",
            "revision_id": "REV-" + revision_identity,
            "decision_id": decision_id,
            "instrument": saved["instrument"],
            "revision_at": cutoff,
            "information_cutoff": cutoff,
            "revision_reason": "IMMUTABLE_DECISION_CONFLICT_ON_REPLAY",
            "previous_payload_sha256": previous_digest,
            "proposed_payload_sha256": proposed_digest,
            "changed_fields": changed_fields or ["PAYLOAD_HASH"],
            "proposed_snapshot": proposed,
            "current_risk_review_ref": risk_assessment.get("risk_review_ref"),
            "current_admission_status": admission.get("status") if isinstance(admission, dict) else None,
            "limitations": [
                "The revision records a new replay observation, not an amendment to the original decision.",
                "Changed fields are descriptive and do not imply that the later assessment supersedes the earlier one.",
            ],
        }
        revision_path = record_decision_revision(root, revision, forecast_root=forecast_root)
        return {
            "status": "IMMUTABLE_RECORD_CONFLICT",
            "revision_status": "RECORDED_AND_READ_BACK",
            "revision_id": revision["revision_id"],
            "revision_path": str(revision_path),
            "decision_id": saved["decision_id"],
            "decision_type": saved["decision_type"],
            "risk_status": saved["risk_assessment"]["status"],
            "current_risk_review_ref": risk_assessment.get("risk_review_ref"),
            "current_risk_review_persisted": False,
            "path": None,
            "record": saved,
            "limitations": [
                "An earlier immutable record with this decision ID was retained unchanged.",
                "The current risk observation is not represented as a persisted update.",
            ],
        }
