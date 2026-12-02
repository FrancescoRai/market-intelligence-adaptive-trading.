"""Reconstruct typed review-only candidate risk inputs from verified local packages."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA = "runtime-candidate-risk-input/0.1.0"


def _reject_constant(value: str):
    raise ValueError("non-standard JSON constant is not accepted: " + value)


def _reject_duplicate_keys(pairs):
    output = {}
    for key, value in pairs:
        if key in output:
            raise ValueError("duplicate JSON key is not accepted: " + str(key))
        output[key] = value
    return output


def load_runtime_candidate_risk_inputs(path: str | Path, *, as_of: str, instrument: str) -> dict[str, Any]:
    """Load hashed broker snapshots plus explicitly approved core risk controls.

    The wrapper JSON contains only paths and an account scope. Relative paths
    resolve beside the wrapper. Optional control reconstruction is rejected
    until each control has a typed loader, so no supplied policy is silently
    ignored.
    """
    wrapper = Path(path).expanduser().resolve()
    try:
        data = json.loads(wrapper.read_text(encoding="utf-8"), parse_constant=_reject_constant,
                          object_pairs_hook=_reject_duplicate_keys)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError("candidate risk wrapper is not strict readable JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("candidate risk wrapper must be an object")
    required = {"schema", "snapshot_package_path", "risk_controls_path"}
    optional = {"expected_account_scope"}
    if set(data) - required - optional or required - set(data):
        raise ValueError("candidate risk wrapper has missing or unknown keys")
    if data.get("schema") != SCHEMA:
        raise ValueError("candidate risk wrapper schema mismatch")
    for key in ("snapshot_package_path", "risk_controls_path"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(key + " must be a non-empty path")

    def resolve(value: str) -> Path:
        candidate = Path(value).expanduser()
        return candidate.resolve() if candidate.is_absolute() else (wrapper.parent / candidate).resolve()

    controls_path = resolve(data["risk_controls_path"])
    from .explicit_risk_controls_loader import load_explicit_risk_controls
    controls = load_explicit_risk_controls(
        controls_path, expected_account_scope=data.get("expected_account_scope"))
    if controls.get("optional_controls"):
        raise ValueError("runtime candidate risk wrapper does not yet reconstruct optional controls")

    snapshot_path = resolve(data["snapshot_package_path"])
    from .risk_snapshot_package_loader import load_verified_risk_snapshot
    snapshots = load_verified_risk_snapshot(
        snapshot_path, expected_account_scope=controls["policy"].account_scope,
        expected_symbol=instrument)
    if snapshots.get("status") != "SNAPSHOTS_RECONSTRUCTED_REVIEW_ONLY":
        raise ValueError("verified risk snapshot package is blocked: " + ",".join(snapshots.get("reason_codes", [])))
    matching = [item for item in snapshots["instruments"]
                if item.symbol.strip().upper() == instrument.strip().upper()]
    if len(matching) != 1:
        raise ValueError("risk package must contain exactly one requested instrument snapshot")

    inputs = {
        "account": snapshots["account"],
        "instrument": matching[0],
        "policy": controls["policy"],
        "proposal": controls["proposal"],
        "exposure_snapshot": snapshots["exposure_snapshot"],
        "exposure_policy": controls["exposure_policy"],
    }
    from .risk_input_bundle_validator import validate_candidate_risk_input_bundle
    validation = validate_candidate_risk_input_bundle(inputs, as_of=as_of, instrument=instrument)
    if validation.get("status") != "STRUCTURAL_PASS":
        raise ValueError("candidate risk snapshot bundle failed PIT validation: " + ",".join(validation.get("reason_codes", [])))
    return inputs
