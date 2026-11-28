"""Read-only composition of decision research utilities for the canonical shadow runtime."""
from __future__ import annotations
from datetime import datetime, timezone

from .abstention_review import review_abstentions
from .market_context_transition_tracker import track_regime_transitions
from .decision_stability_monitor import monitor_decision_stability
from .decision_feedback_bridge import compile_feedback_bridge
from .decision_revision_history import compare_decision_revisions
from .scenario_alternative_comparison import compare_scenario_alternatives
from .scenario_duplicate_detector import detect_duplicates
from .shadow_veto_reason_rollup import rollup_veto_reasons
from .event_overlap_detector import detect_event_overlaps
from .evidence_degradation_incidents import record_evidence_degradation
from .research_issue_prioritization import prioritize_research_issues
from .decision_traceability_index import build_decision_traceability_index
from .decision_cross_timeframe_consistency import compare_timeframe_biases
from .research_feedback_packet import build_feedback_packet
from .decision_memory import list_decision_revisions


def _utc(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timezone-aware timestamp required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def build_decision_research_telemetry(
    *, instrument, cutoff, memory_root, historical_decisions, outcome_rows,
    methodology_attribution, error_taxonomy, current_decision_id,
    market_decision, scenarios, scenario_ranking, lifecycle_by_scenario,
    evidence, context, veto, freshness, event_risk, global_market_context,
    macro_context_status, gate_summary, forecast_root=None,
):
    """Build cutoff-valid descriptive artefacts without changing runtime gates."""
    cutoff_time = _utc(cutoff)
    decisions = [row for row in historical_decisions if isinstance(row, dict)]
    outcomes = [row for row in outcome_rows if isinstance(row, dict)]

    revisions = []
    revision_error = None
    try:
        revisions = [
            row for row in list_decision_revisions(memory_root, forecast_root=forecast_root)
            if row.get("instrument") == instrument
            and _utc(row.get("revision_at")) <= cutoff_time
        ]
        revision_status = "AVAILABLE"
    except (OSError, ValueError, TypeError, KeyError) as exc:
        revision_status = "BLOCKED"
        revision_error = type(exc).__name__
        revisions = []
    revision_history = compare_decision_revisions(revisions)
    revision_history["status"] = revision_status
    if revision_error:
        revision_history["error_type"] = revision_error

    alternatives = []
    ranked = scenario_ranking.get("ranked_candidates", []) if isinstance(scenario_ranking, dict) else []
    for row in ranked if isinstance(ranked, list) else []:
        if not isinstance(row, dict):
            continue
        scenario_id = row.get("scenario_id")
        lifecycle = lifecycle_by_scenario.get(str(scenario_id), {}) if scenario_id is not None else {}
        lifecycle_status = lifecycle.get("status", "UNKNOWN") if isinstance(lifecycle, dict) else "UNKNOWN"
        alternatives.append({**row, "lifecycle": lifecycle_status})
    alternative_comparison = compare_scenario_alternatives(alternatives)
    duplicate_detection = detect_duplicates(scenarios.get("candidates", []) if isinstance(scenarios, dict) else [])

    timeframe_bias = {}
    evidence_timeframes = evidence.get("timeframes", []) if isinstance(evidence, dict) else []
    for row in evidence_timeframes if isinstance(evidence_timeframes, list) else []:
        if not isinstance(row, dict) or row.get("status") != "AVAILABLE":
            continue
        score = row.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            continue
        if not (-float("inf") < float(score) < float("inf")):
            continue
        timeframe_bias[str(row.get("timeframe"))] = (
            "BULLISH" if score >= 0.20 else "BEARISH" if score <= -0.20 else "NEUTRAL"
        )
    cross_timeframe_consistency = compare_timeframe_biases(timeframe_bias)

    stability_rows = [
        {**row, "as_of": row.get("decision_at"), "directional_bias": row.get("direction")}
        for row in decisions if row.get("decision_at")
    ]
    decision_stability = monitor_decision_stability(stability_rows, as_of=cutoff, window=5)
    transition_rows = [
        {**row, "as_of": row.get("decision_at")}
        for row in decisions if row.get("decision_at") and row.get("regime")
    ]
    market_transitions = track_regime_transitions(transition_rows, as_of=cutoff)

    veto_rollup = rollup_veto_reasons(decisions, as_of=cutoff)
    traceability_index = build_decision_traceability_index(decisions, cutoff=cutoff)
    feedback_bridge = compile_feedback_bridge(decisions, outcomes, as_of=cutoff)

    abstention_rows = []
    for outcome in outcomes:
        parent = next((row for row in decisions if row.get("decision_id") == outcome.get("decision_id")), None)
        if not isinstance(parent, dict) or parent.get("decision_type") not in {"NO_TRADE", "WATCH", "REVIEW", "DEFER", "BLOCKED"}:
            continue
        risk = parent.get("risk_assessment", {}) if isinstance(parent.get("risk_assessment"), dict) else {}
        admission = parent.get("admission_assessment", {}) if isinstance(parent.get("admission_assessment"), dict) else {}
        reasons = []
        for source in (risk.get("reason_codes", []), admission.get("reason_codes", []), admission.get("blockers", [])):
            if isinstance(source, list):
                reasons.extend(source)
        abstention_rows.append({
            **outcome,
            "as_of": outcome.get("decision_as_of") or parent.get("decision_at"),
            "classification": parent.get("decision_type"),
            "reason_codes": sorted(set(str(item) for item in reasons if item is not None)),
        })
    abstentions = review_abstentions(abstention_rows, as_of=cutoff)

    event_overlap = detect_event_overlaps(
        event_risk.get("events", []) if isinstance(event_risk, dict) else [],
        as_of=cutoff,
    )

    degradation_inputs = []
    quality_map = context.get("quality", {}) if isinstance(context, dict) else {}
    timeframe_contexts = context.get("timeframes", {}) if isinstance(context, dict) else {}
    freshness_map = {
        row.get("timeframe"): row for row in freshness.get("observations", [])
        if isinstance(row, dict)
    } if isinstance(freshness, dict) else {}
    for timeframe, timeframe_payload in timeframe_contexts.items() if isinstance(timeframe_contexts, dict) else []:
        quality = quality_map.get(timeframe, {}) if isinstance(quality_map, dict) else {}
        available_at = timeframe_payload.get("latest_available_at") if isinstance(timeframe_payload, dict) else None
        freshness_row = freshness_map.get(timeframe, {})
        quality_status = (
            "INVALID" if not isinstance(quality, dict) or quality.get("accepted") is not True
            else "DEGRADED" if quality.get("warnings") else "GOOD"
        )
        freshness_status = "STALE" if freshness_row.get("status") in {"STALE", "FUTURE"} else None
        degradation_inputs.append({
            "source_id": "OHLC:" + instrument + ":" + str(timeframe),
            "source_family": "BROKER_OHLC", "instrument": instrument,
            "timeframe": timeframe, "available_at": available_at,
            "freshness": freshness_status, "quality": quality_status,
            "available": bool(available_at),
        })

    if isinstance(event_risk, dict):
        snapshot = event_risk.get("calendar_snapshot", {})
        exclusions = event_risk.get("excluded", [])
        reasons = {str(row.get("reason")) for row in exclusions if isinstance(row, dict)}
        degradation_inputs.append({
            "source_id": "EVENT_CALENDAR:" + instrument, "source_family": "ECONOMIC_CALENDAR",
            "instrument": instrument,
            "available_at": snapshot.get("source_as_of") if isinstance(snapshot, dict) else None,
            "available": bool(isinstance(snapshot, dict) and snapshot.get("snapshot_valid")),
            "freshness": "STALE" if any("STALE" in reason for reason in reasons) else None,
            "quality": "BLOCKED" if event_risk.get("status") in {"BLOCKED", "INCOMPLETE", "NOT_RUN"} else "GOOD",
        })

    if isinstance(global_market_context, dict):
        domains = global_market_context.get("domains", {})
        for domain, info in domains.items() if isinstance(domains, dict) else []:
            if not isinstance(info, dict):
                continue
            degradation_inputs.append({
                "source_id": "GLOBAL:" + str(domain), "source_family": "GLOBAL_MARKET_CONTEXT",
                "instrument": instrument, "available": info.get("count", 0) > 0,
                "freshness": "STALE" if info.get("stale_count", 0) > 0 else None,
                "quality": "DEGRADED" if info.get("freshness_unassessed_count", 0) > 0 else "GOOD",
            })

    if isinstance(macro_context_status, dict):
        degradation_inputs.append({
            "source_id": "MACRO:US_MACRO_DAILY", "source_family": "MACRO",
            "instrument": instrument, "available": macro_context_status.get("status") == "AVAILABLE",
            "quality": "BLOCKED" if macro_context_status.get("status") == "BLOCKED" else "GOOD",
        })
    degradation = record_evidence_degradation(degradation_inputs, as_of=cutoff)

    blockers = gate_summary.get("blockers", []) if isinstance(gate_summary, dict) else []
    incomplete = gate_summary.get("incomplete", []) if isinstance(gate_summary, dict) else []
    historical_reasons = {}
    for row in decisions:
        risk = row.get("risk_assessment", {}) if isinstance(row.get("risk_assessment"), dict) else {}
        admission = row.get("admission_assessment", {}) if isinstance(row.get("admission_assessment"), dict) else {}
        reasons = (risk.get("reason_codes", []) if isinstance(risk.get("reason_codes"), list) else [])
        reasons += admission.get("blockers", []) if isinstance(admission.get("blockers"), list) else []
        for reason in reasons:
            historical_reasons[str(reason)] = historical_reasons.get(str(reason), 0) + 1
    issues = []
    for code in sorted(set(str(item) for item in blockers)):
        issues.append({
            "issue_id": "GATE:" + code, "severity": "HIGH",
            "recurrence": historical_reasons.get(code, 0), "blocks_gate": True,
            "description": "Runtime admission blocker",
        })
    for code in sorted(set(str(item) for item in incomplete)):
        issues.append({
            "issue_id": "INCOMPLETE:" + code, "severity": "MEDIUM",
            "recurrence": historical_reasons.get(code, 0), "blocks_gate": False,
            "description": "Runtime gate lacks complete source coverage",
        })
    for incident in degradation.get("incidents", []):
        for reason in incident.get("reason_codes", []):
            issues.append({
                "issue_id": "SOURCE:" + str(incident.get("source_id")) + ":" + reason,
                "severity": "HIGH" if reason in {"SOURCE_UNAVAILABLE", "STALE_EVIDENCE", "QUALITY_DEGRADED"} else "MEDIUM",
                "recurrence": historical_reasons.get(reason, 0),
                "blocks_gate": reason in {"SOURCE_UNAVAILABLE", "STALE_EVIDENCE", "QUALITY_DEGRADED"},
                "source_id": incident.get("source_id"),
                "description": "Evidence degradation requires review",
            })
    research_priorities = prioritize_research_issues(issues)

    methodology_rows = [
        row for row in methodology_attribution.get("records", [])
        if isinstance(row, dict) and row.get("decision_id") == current_decision_id
    ] if isinstance(methodology_attribution, dict) else []
    error_rows = [
        row for row in error_taxonomy.get("records", [])
        if isinstance(row, dict) and row.get("decision_id") == current_decision_id
    ] if isinstance(error_taxonomy, dict) else []
    current_outcomes = [row for row in outcomes if row.get("decision_id") == current_decision_id]
    research_feedback = build_feedback_packet(
        decision=market_decision,
        outcome=current_outcomes if current_outcomes else {"status": "PENDING", "reason": "NO_OUTCOME_LINKED"},
        methodology_attribution=methodology_rows,
        error_labels=error_rows,
        as_of=cutoff,
    )

    return {
        "scenario_alternative_comparison": alternative_comparison,
        "scenario_duplicate_detection": duplicate_detection,
        "cross_timeframe_decision_consistency": cross_timeframe_consistency,
        "decision_stability_monitor": decision_stability,
        "market_context_transitions": market_transitions,
        "decision_veto_reason_rollup": veto_rollup,
        "decision_traceability_index": traceability_index,
        "decision_feedback_bridge": feedback_bridge,
        "decision_revision_history": revision_history,
        "abstention_review": abstentions,
        "event_overlap_analysis": event_overlap,
        "evidence_degradation_incidents": degradation,
        "research_issue_prioritization": research_priorities,
        "research_feedback_packet": research_feedback,
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False,
    }
