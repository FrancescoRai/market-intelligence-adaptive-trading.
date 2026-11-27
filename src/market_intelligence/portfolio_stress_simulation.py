"""Deterministic portfolio stress scenarios over caller-provided exposures.

Linear factor shock approximation; intentionally fail-closed on malformed inputs.
"""
from __future__ import annotations
import hashlib
import json
import math


def _hash(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def stress_portfolio(exposures, scenarios, *, as_of):
    invalid = []
    rows = []
    outputs = []
    if not isinstance(exposures, (list, tuple)) or not exposures:
        invalid.append({"scope": "exposures", "reason": "EMPTY_OR_INVALID_EXPOSURES"})
        exposures = []
    if not isinstance(scenarios, (list, tuple)) or not scenarios:
        invalid.append({"scope": "scenarios", "reason": "EMPTY_OR_INVALID_SCENARIOS"})
        scenarios = []

    for i, item in enumerate(exposures):
        try:
            if not isinstance(item, dict):
                raise ValueError
            factor = item.get("factor")
            value = item.get("signed_exposure")
            if not isinstance(factor, str) or not factor.strip() or isinstance(value, bool):
                raise ValueError
            value = float(value)
            if not math.isfinite(value):
                raise ValueError
            rows.append({"factor": factor.strip(), "signed_exposure": value})
        except (TypeError, ValueError, OverflowError):
            invalid.append({"index": i, "reason": "INVALID_EXPOSURE"})

    seen_ids = set()
    for i, scenario in enumerate(scenarios):
        try:
            if not isinstance(scenario, dict):
                raise ValueError
            sid = scenario.get("scenario_id")
            shocks = scenario.get("factor_shocks")
            if not isinstance(sid, str) or not sid.strip() or sid in seen_ids:
                raise ValueError
            if not isinstance(shocks, dict) or not shocks:
                raise ValueError
            seen_ids.add(sid)
            normalized = {}
            for factor, raw in shocks.items():
                if not isinstance(factor, str) or not factor.strip() or isinstance(raw, bool):
                    raise ValueError
                shock = float(raw)
                if not math.isfinite(shock):
                    raise ValueError
                normalized[factor.strip()] = shock
            outputs.append({"scenario_id": sid, "factor_shocks": normalized})
        except (TypeError, ValueError, OverflowError):
            invalid.append({"index": i, "reason": "INVALID_SCENARIO"})

    calculated = []
    for scenario in outputs:
        impact = 0.0
        covered, uncovered = [], []
        for exposure in rows:
            factor = exposure["factor"]
            if factor not in scenario["factor_shocks"]:
                uncovered.append(factor)
                continue
            impact += exposure["signed_exposure"] * scenario["factor_shocks"][factor]
            covered.append(factor)
        calculated.append({
            "scenario_id": scenario["scenario_id"],
            "estimated_pnl": impact,
            "covered_factors": sorted(set(covered)),
            "uncovered_factors": sorted(set(uncovered)),
            "coverage_status": "PARTIAL" if uncovered else "COMPLETE",
            "factor_shocks": scenario["factor_shocks"],
        })

    status = (
        "BLOCKED" if invalid else
        "PASS" if calculated and all(x["coverage_status"] == "COMPLETE" for x in calculated) else
        "INCOMPLETE"
    )
    payload = {
        "schema_version": "portfolio-stress-simulation/0.2.0",
        "as_of": as_of,
        "status": status,
        "scenarios": calculated,
        "invalid_inputs": invalid,
        "blockers": ["INVALID_STRESS_INPUTS"] if invalid else [],
        "limitations": [
            "Linear exposure shock approximation only; factor mapping and exposure currency must be consistent.",
            "No nonlinear option risk, convexity, liquidity, margin, execution, or cross-factor interaction.",
            "Partial coverage must not be interpreted as full portfolio stress.",
            "Stress outcomes are hypothetical, not forecasts.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    payload["stress_hash"] = _hash(payload)
    return payload
