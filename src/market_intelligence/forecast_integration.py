"""Bridge configured multi-timeframe scenario assessments into the forecast ledger."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from typing import Any

from .forecast_ledger import record_forecast, validate_forecast_record


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _utc_timestamp(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _stable_forecast_id(
    *,
    instrument: str,
    scenario_id: str,
    issued_at: str,
    record_type: str,
) -> str:
    identity = "|".join((record_type, instrument, scenario_id, issued_at))
    return "fc_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32]


def build_scenario_ledger_records(
    context: dict,
    scenario_definitions: list[dict],
    *,
    issued_at: str,
) -> list[dict]:
    """Freeze every configured scenario as a forecast or explicit no-trade record.

    ACTIVE scenarios become conditional FORECAST records. Every other status
    becomes a scenario-specific NO_TRADE record. The configured evaluation
    rule is mandatory and frozen before the evaluation horizon begins.
    """
    if not isinstance(context, dict):
        raise ValueError("Multi-timeframe context must be an object")
    if not isinstance(scenario_definitions, list) or not scenario_definitions:
        raise ValueError("Forecast ledger requires at least one configured scenario")
    scenarios = context.get("scenarios")
    if not isinstance(scenarios, list) or len(scenarios) != len(scenario_definitions):
        raise ValueError("Scenario results do not match the configured definitions")

    instrument = context.get("instrument")
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("Forecast ledger requires an instrument")
    information_cutoff = _utc_timestamp(context.get("as_of"), "information_cutoff")
    issued = _utc_timestamp(issued_at, "issued_at")
    if issued < information_cutoff:
        raise ValueError("issued_at cannot precede the evidence information_cutoff")

    graph = context.get("evidence_graph")
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list):
        raise ValueError("Forecast ledger requires the merged evidence graph")
    evidence_refs = []
    for node in graph["nodes"]:
        if not isinstance(node, dict):
            raise ValueError("Evidence graph contains a non-object node")
        evidence_id = node.get("node_id")
        available_at = _utc_timestamp(node.get("available_at"), "evidence.available_at")
        if available_at > information_cutoff:
            raise ValueError("Evidence graph contains evidence after information_cutoff")
        evidence_refs.append({
            "evidence_id": evidence_id,
            "available_at": available_at.isoformat().replace("+00:00", "Z"),
        })

    graph_hash = _canonical_hash(graph)
    history = context.get("historical_context")
    history_hash = _canonical_hash(history) if isinstance(history, dict) else None
    alternative_scenarios = []

    for definition, result in zip(scenario_definitions, scenarios):
        if not isinstance(definition, dict) or not isinstance(result, dict):
            raise ValueError("Scenario definitions and results must be objects")
        evaluation = definition.get("evaluation")
        if not isinstance(evaluation, dict) or not evaluation:
            raise ValueError(
                f"{result.get('scenario_id', '<unknown>')} requires a non-empty evaluation object "
                "before --record-forecast-ledger can be used"
            )
        if result.get("scenario_id") != definition.get("scenario_id"):
            raise ValueError("Scenario result order/identity differs from configured definitions")
        horizon_minutes = definition.get("horizon_minutes")
        if not isinstance(horizon_minutes, int) or isinstance(horizon_minutes, bool) or horizon_minutes <= 0:
            raise ValueError("Every scenario requires a positive horizon_minutes")
        horizon_end = issued + timedelta(minutes=horizon_minutes)
        status = result.get("status")
        if status not in {"ACTIVE", "WATCH", "WAITING", "INVALIDATED", "INSUFFICIENT_DATA", "NOT_CONFIGURED"}:
            raise ValueError(f"Unsupported scenario status for ledger: {status}")
        scenario_id = result.get("scenario_id")
        alternative_scenarios.append({
            "scenario_id": scenario_id,
            "hypothesis": result.get("hypothesis"),
            "status": status,
            "title": result.get("title"),
            "coverage": result.get("coverage"),
        })

    records = []
    for definition, result in zip(scenario_definitions, scenarios):
        scenario_id = result["scenario_id"]
        status = result["status"]
        horizon_minutes = definition["horizon_minutes"]
        horizon_end = issued + timedelta(minutes=horizon_minutes)
        common = {
            "forecast_id": _stable_forecast_id(
                instrument=instrument,
                scenario_id=scenario_id,
                issued_at=issued.isoformat().replace("+00:00", "Z"),
                record_type="FORECAST" if status == "ACTIVE" else "NO_TRADE",
            ),
            "instrument": instrument,
            # The ledger timeframe is the executable outcome-measurement
            # timeframe. Preserve the broader analysis scope separately.
            "timeframe": evaluation.get("timeframe"),
            "scenario_timeframe": result.get("timeframe", "MULTI"),
            "issued_at": issued.isoformat().replace("+00:00", "Z"),
            "information_cutoff": information_cutoff.isoformat().replace("+00:00", "Z"),
            "horizon_start_at": issued.isoformat().replace("+00:00", "Z"),
            "horizon_end_at": horizon_end.isoformat().replace("+00:00", "Z"),
            "model_version": "scenario-engine/0.2.0",
            "evaluation": definition["evaluation"],
            "evidence_refs": evidence_refs,
            "methodology_versions": {
                "scenario_engine": result.get("schema_version", "unknown"),
                "evidence_graph": graph.get("schema_version", "unknown"),
            },
            "context_refs": {
                "evidence_graph_sha256": graph_hash,
                "evidence_node_count": len(evidence_refs),
                "historical_context_sha256": history_hash,
            },
            "limitations": list(result.get("limitations", [])) + [
                "Ledger records a conditional assessment, not an order or execution authorization.",
                "Outcome evaluation must use the frozen evaluation rule and evidence available by evaluated_at.",
            ],
        }
        if status == "ACTIVE":
            record = {
                **common,
                "record_type": "FORECAST",
                "scenario": {
                    "scenario_id": scenario_id,
                    "hypothesis": result["hypothesis"],
                    "statement": result["title"],
                    "status_at_issuance": status,
                    "trigger": {
                        "definitions": result.get("trigger_definitions", []),
                        "evaluations": result.get("trigger_evaluations", []),
                    },
                    "invalidation": {
                        "definitions": result.get("invalidation_definitions", []),
                        "evaluations": result.get("invalidation_evaluations", []),
                    },
                    "coverage": result.get("coverage", {}),
                    "horizon_minutes": horizon_minutes,
                },
                "assumptions": {
                    "alternative_scenario_states": [
                        item for item in alternative_scenarios
                        if item["scenario_id"] != scenario_id
                    ],
                },
            }
        else:
            record = {
                **common,
                "record_type": "NO_TRADE",
                "scenario": None,
                "no_trade_reason": (
                    f"Scenario {scenario_id} was not ACTIVE at issuance; "
                    f"scenario status was {status}."
                ),
                "assumptions": {
                    "scenario_id": scenario_id,
                    "hypothesis": result.get("hypothesis"),
                    "status_at_issuance": status,
                    "title": result.get("title"),
                    "coverage": result.get("coverage", {}),
                    "trigger_evaluations": result.get("trigger_evaluations", []),
                    "invalidation_evaluations": result.get("invalidation_evaluations", []),
                    "alternative_scenario_states": [
                        item for item in alternative_scenarios
                        if item["scenario_id"] != scenario_id
                    ],
                },
            }
        records.append(record)
    return records


def persist_scenario_ledger_records(
    root: str,
    context: dict,
    scenario_definitions: list[dict],
    *,
    issued_at: str,
) -> list[dict]:
    """Persist prepared scenario records and return their stable IDs and types."""
    records = build_scenario_ledger_records(
        context, scenario_definitions, issued_at=issued_at
    )
    # Validate the complete batch before the first immutable write.
    records = [validate_forecast_record(record) for record in records]
    persisted = []
    for record in records:
        path = record_forecast(root, record)
        persisted.append({
            "forecast_id": record["forecast_id"],
            "record_type": record["record_type"],
            "scenario_id": (
                record["scenario"]["scenario_id"]
                if record["record_type"] == "FORECAST"
                else record["assumptions"]["scenario_id"]
            ),
            "path": str(path),
        })
    return persisted
