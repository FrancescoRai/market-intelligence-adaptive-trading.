"""Deterministic decision review composition; explicitly non-authorizing."""
from __future__ import annotations

from .market_state_scenario_adapter import evaluate_market_state_scenarios
from .no_trade_gate import evaluate_no_trade_gate
from .deterministic_risk import calculate_position_size
from .snapshot_integrity import audit_market_state_snapshot


def build_decision_review(*, snapshot: dict, scenario_definitions: list[dict], quality_accepted: bool | None,
                          spread_within_limit: bool | None, market_data_fresh: bool | None,
                          evidence_consistent: bool | None, risk_inputs: dict | None = None,
                          risk_approved: bool | None = None, additional_blockers: list[str] | None = None, selected_scenario_id: str | None = None) -> dict:
    """Compose bounded scenario evaluation, optional sizing and fail-closed gates."""
    for name, value in (("quality_accepted", quality_accepted),
                        ("spread_within_limit", spread_within_limit),
                        ("market_data_fresh", market_data_fresh),
                        ("evidence_consistent", evidence_consistent),
                        ("risk_approved", risk_approved)):
        if value is not None and type(value) is not bool:
            raise ValueError(f"{name} must be bool or None")
    if risk_inputs is not None and risk_approved is not None:
        raise ValueError("provide risk_inputs or risk_approved, not both")
    if additional_blockers is not None and (
        not isinstance(additional_blockers, list)
        or not all(isinstance(item, str) and item.strip() for item in additional_blockers)
    ):
        raise ValueError("additional_blockers must be a list of non-empty strings")

    integrity = audit_market_state_snapshot(snapshot)
    blockers = list(additional_blockers or [])
    blockers.extend("snapshot integrity: " + item for item in integrity["errors"])
    evaluated = None
    active = []
    if integrity["valid"]:
        evaluated = evaluate_market_state_scenarios(snapshot, scenario_definitions)
        active = [s for s in evaluated["scenarios"] if s["status"] == "ACTIVE"]
    else:
        evaluated = {
            "adapter_schema_version": "skipped-invalid-snapshot",
            "instrument": integrity["instrument"],
            "snapshot_as_of": integrity["snapshot_as_of"],
            "scenario_count": 0,
            "scenarios": [],
            "execution_authorized": False,
        }

    risk_result = None
    sizing_ok = risk_approved
    if risk_inputs is not None:
        if not isinstance(risk_inputs, dict):
            raise ValueError("risk_inputs must be a mapping")
        try:
            risk_result = calculate_position_size(**risk_inputs).to_dict()
            sizing_ok = risk_result["approved"] is True
            if not sizing_ok:
                blockers.extend(risk_result.get("reasons", ()))
        except (TypeError, ValueError) as exc:
            sizing_ok = False
            blockers.append("risk sizing input error: " + str(exc))
    elif risk_approved is None:
        sizing_ok = None

    selected = None
    if selected_scenario_id is not None:
        if not isinstance(selected_scenario_id, str) or not selected_scenario_id.strip():
            raise ValueError("selected_scenario_id must be a non-empty string when provided")
        selected = next((s for s in active if s.get("scenario_id") == selected_scenario_id), None)
        if selected is None:
            blockers.append("selected scenario is not ACTIVE in evaluated set")
    elif len(active) == 1:
        selected = active[0]
    elif len(active) > 1:
        blockers.append("multiple ACTIVE scenarios require explicit selection")
    directional_active = {s.get("hypothesis") for s in active if s.get("hypothesis") in {"BULLISH", "BEARISH"}}
    directional_conflict = len(directional_active) > 1
    if directional_conflict:
        blockers.append("opposing BULLISH and BEARISH scenarios are simultaneously ACTIVE")
    scenario_valid = selected is not None and integrity["valid"] and not directional_conflict
    if not active:
        blockers.append("no ACTIVE scenario in evaluated set")
    gate = evaluate_no_trade_gate(
        data_quality_accepted=quality_accepted,
        risk_approved=sizing_ok,
        scenario_valid=scenario_valid,
        spread_within_limit=spread_within_limit,
        market_data_fresh=market_data_fresh,
        evidence_consistent=evidence_consistent,
        additional_blockers=blockers,
    )
    return {
        "schema_version": "decision-review/0.3.0",
        "instrument": integrity["instrument"],
        "as_of": integrity["snapshot_as_of"],
        "snapshot_integrity": integrity,
        "scenario_evaluation": evaluated,
        "active_scenario_ids": [s["scenario_id"] for s in active],
        "selected_scenario": selected,
        "directional_conflict": directional_conflict,
        "risk_sizing": risk_result,
        "gate": gate,
        "review_status": gate["decision"],
        "execution_authorized": False,
        "automated_execution_authorized": False,
        "limitations": [
            "Review composition is deterministic and does not infer probabilities or execute orders.",
            "Freshness, spread, quality and evidence-consistency assertions are external inputs and must be independently measured.",
            "ELIGIBLE_FOR_REVIEW is not approval to trade or authorization to execute.",
        ],
    }
