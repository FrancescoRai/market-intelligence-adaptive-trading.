"""Reconstruct typed review-only candidate risk inputs from verified local packages."""
from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from datetime import timedelta
from pathlib import Path
from typing import Any

SCHEMA = "runtime-candidate-risk-input/0.2.0"


@dataclass(frozen=True)
class RuntimeQuoteSnapshot:
    envelope: Any
    spread_price: Decimal


def _decimal(value: Any, label: str, *, optional: bool = False):
    if value is None and optional:
        return None
    if isinstance(value, bool) or value is None:
        raise ValueError(label + " must be a finite decimal")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(label + " must be a finite decimal") from exc
    if not number.is_finite():
        raise ValueError(label + " must be a finite decimal")
    return number


def _pipeline_options(raw: dict[str, Any], *, controls_path: Path, snapshots: dict[str, Any], as_of: str, proposal: Any):
    required = {"risk_profile", "account_state_policy", "daily_loss_policy", "drawdown_policy",
        "transaction_cost_policy", "quote_snapshot", "aggregate_risk_limit", "projected_margin_policy",
        "candidate_margin_requirement", "margin_calculation_basis", "quote_max_age_seconds", "pending_order_snapshot",
        "pending_order_max_age_seconds", "risk_snapshot_max_age_seconds", "risk_snapshot_max_skew_seconds", "risk_reference_store_path",
        "circuit_breaker_store_path", "capture_daily_baseline_if_missing"}
    if set(raw) - required or required - set(raw):
        raise ValueError("runtime optional risk controls require the complete typed control set")
    from .account_state_risk_guard import AccountStateRiskPolicy
    from .daily_loss_risk_guard import DailyLossPolicy
    from .drawdown_risk_guard import DrawdownPolicy
    from .projected_margin_review import BrokerMarginEstimate, ProjectedMarginPolicy
    from .risk_configuration_profile import RiskConfigurationProfile
    from .transaction_cost_risk_guard import TransactionCostPolicy

    profile = raw["risk_profile"]
    profile_keys = {"profile_id", "version", "required_controls", "optional_controls",
                    "maximum_missing_controls", "approval_reference", "account_scope"}
    if not isinstance(profile, dict) or set(profile) != profile_keys:
        raise ValueError("risk_profile keys are invalid")
    for key in ("required_controls", "optional_controls"):
        if not isinstance(profile[key], list) or not all(isinstance(item, str) for item in profile[key]):
            raise ValueError("risk_profile control lists are invalid")
    max_missing = profile["maximum_missing_controls"]
    if isinstance(max_missing, bool) or not isinstance(max_missing, int) or max_missing < 0:
        raise ValueError("risk_profile maximum_missing_controls is invalid")
    typed_profile = RiskConfigurationProfile(profile["profile_id"], profile["version"],
        tuple(profile["required_controls"]), tuple(profile["optional_controls"]), max_missing,
        profile["approval_reference"], profile["account_scope"])

    def policy_values(name: str, required_keys: set[str], optional_keys: set[str] = ()):
        value = raw[name]
        if not isinstance(value, dict) or set(value) - required_keys - optional_keys or required_keys - set(value):
            raise ValueError(name + " keys are invalid")
        return value

    account_policy = policy_values("account_state_policy", {"max_margin_used_fraction_of_equity", "min_free_margin"}, {"min_margin_level_percent"})
    daily_policy = policy_values("daily_loss_policy", {"max_loss_fraction"}, {"max_loss_amount"})
    drawdown_policy = policy_values("drawdown_policy", {"max_drawdown_fraction"}, {"max_drawdown_amount"})
    cost_policy = policy_values("transaction_cost_policy", {"max_spread_price"}, {"max_slippage_price", "require_fresh_quote"})
    margin_policy = policy_values("projected_margin_policy", {"minimum_free_margin_after"}, {"minimum_margin_level_percent_after"})
    quote_raw = raw["quote_snapshot"]
    if not isinstance(quote_raw, dict) or set(quote_raw) != {"envelope", "spread_price"}:
        raise ValueError("quote_snapshot must contain envelope and spread_price")
    from .risk_snapshot_package_loader import _envelope
    quote_envelope = _envelope(quote_raw["envelope"])
    if quote_envelope.schema_name != "QuoteSnapshot":
        raise ValueError("quote snapshot schema mismatch")
    age = raw["quote_max_age_seconds"]
    if isinstance(age, bool) or not isinstance(age, int) or age <= 0:
        raise ValueError("quote_max_age_seconds must be a positive integer")
    from datetime import datetime, timezone
    def stamp(value):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None: raise ValueError("quote timestamps must be timezone-aware")
        return parsed.astimezone(timezone.utc)
    cutoff = stamp(as_of)
    observed, received = stamp(quote_envelope.observed_at), stamp(quote_envelope.received_at)
    account_env = snapshots["account"].envelope
    risk_age=raw["risk_snapshot_max_age_seconds"];risk_skew=raw["risk_snapshot_max_skew_seconds"]
    if isinstance(risk_age,bool) or not isinstance(risk_age,int) or risk_age<=0:
        raise ValueError("risk_snapshot_max_age_seconds must be a positive integer")
    if isinstance(risk_skew,bool) or not isinstance(risk_skew,int) or risk_skew<0:
        raise ValueError("risk_snapshot_max_skew_seconds must be a nonnegative integer")
    core_envelopes=[snapshots["account"].envelope,snapshots["instruments"][0].envelope,snapshots["exposure_snapshot"].envelope]
    core_observed=[]
    for envelope in core_envelopes:
        observed_at,received_at=stamp(envelope.observed_at),stamp(envelope.received_at)
        if received_at<observed_at or received_at>cutoff or (cutoff-observed_at).total_seconds()>risk_age:
            raise ValueError("risk snapshot bundle is stale, future-dated, or exceeds maximum age")
        core_observed.append(observed_at)
    if (quote_envelope.quality_status != "VALID" or quote_envelope.freshness_status != "FRESH"
        or received < observed or received > cutoff or observed > cutoff
        or (cutoff-observed).total_seconds() > age
        or any(getattr(quote_envelope, key) != getattr(account_env, key) for key in ("account_scope", "broker", "server"))):
        raise ValueError("quote snapshot is invalid, stale, future-dated, or identity-mismatched at decision cutoff")
    quote = RuntimeQuoteSnapshot(quote_envelope, _decimal(quote_raw["spread_price"], "spread_price"))

    pending = raw["pending_order_snapshot"]
    pending_keys = {"status", "complete", "quality_status", "freshness_status", "snapshot_id",
        "source", "broker", "server", "account_scope", "observed_at", "received_at", "orders_count", "orders"}
    if not isinstance(pending, dict) or set(pending) != pending_keys:
        raise ValueError("pending_order_snapshot keys are invalid")
    pending_age = raw["pending_order_max_age_seconds"]
    if isinstance(pending_age, bool) or not isinstance(pending_age, int) or pending_age <= 0:
        raise ValueError("pending_order_max_age_seconds must be a positive integer")
    pending_observed, pending_received = stamp(pending["observed_at"]), stamp(pending["received_at"])
    orders = pending["orders"]
    if not isinstance(orders, list):
        raise ValueError("pending-order snapshot orders must be a list")
    if (pending["status"] != "VALID" or pending["complete"] is not True
        or pending["quality_status"] != "VALID" or pending["freshness_status"] != "FRESH"
        or not isinstance(pending["snapshot_id"], str) or not pending["snapshot_id"].strip()
        or not isinstance(pending["source"], str) or not pending["source"].strip()
        or not isinstance(pending["orders_count"], int) or isinstance(pending["orders_count"], bool)
        or pending["orders_count"] != len(orders)):
        raise ValueError("pending-order snapshot is incomplete or invalid")
    if (pending_observed > pending_received or pending_received > cutoff
        or (cutoff-pending_observed).total_seconds() > pending_age
        or any(pending[key] != getattr(account_env, key) for key in ("account_scope", "broker", "server"))):
        raise ValueError("pending-order snapshot is stale, future-dated, or identity-mismatched")
    observed_set=core_observed+[observed, pending_observed]
    if (cutoff-pending_observed).total_seconds()>risk_age or max(observed_set)-min(observed_set)>timedelta(seconds=risk_skew):
        raise ValueError("risk input snapshots exceed configured point-in-time skew")
    from .aggregate_stop_risk import PendingOrderStopRiskInput
    typed_pending_orders=[]
    order_keys={"order_id","instrument","side","order_type","limit_price","stop_loss","remaining_quantity","observed_at","source","snapshot_id"}
    for row in orders:
        if not isinstance(row,dict) or set(row)!=order_keys:
            raise ValueError("pending order row keys are invalid")
        order_time=stamp(row["observed_at"])
        if (order_time>pending_observed or order_time>cutoff or (cutoff-order_time).total_seconds()>pending_age
            or not isinstance(row["source"],str) or not row["source"].strip()
            or not isinstance(row["snapshot_id"],str) or not row["snapshot_id"].strip()):
            raise ValueError("pending order row provenance or cutoff is invalid")
        if row["side"] not in {"BUY","SELL"} or row["order_type"]!="LIMIT":
            raise ValueError("only explicit BUY/SELL LIMIT orders are supported for stop-risk review")
        typed_pending_orders.append(PendingOrderStopRiskInput(
            order_id=row["order_id"],symbol=row["instrument"],side=row["side"],order_type=row["order_type"],
            entry_price=_decimal(row["limit_price"],"pending limit price"),stop_loss=_decimal(row["stop_loss"],"pending protective stop"),
            remaining_quantity=_decimal(row["remaining_quantity"],"pending remaining quantity"),observed_at=row["observed_at"],
            source=row["source"],snapshot_id=row["snapshot_id"]))

    def local_path(key: str) -> Path:
        value = raw[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(key + " must be an explicit path")
        candidate = Path(value).expanduser()
        resolved = candidate.resolve() if candidate.is_absolute() else (controls_path.parent / candidate).resolve()
        if not resolved.is_file():
            raise ValueError(key + " must reference an existing reviewed ledger")
        return resolved

    if not isinstance(raw["capture_daily_baseline_if_missing"], bool):
        raise ValueError("capture_daily_baseline_if_missing must be boolean")
    if not isinstance(raw["margin_calculation_basis"], str) or not raw["margin_calculation_basis"].strip():
        raise ValueError("margin_calculation_basis is required")
    margin=raw["candidate_margin_requirement"]
    margin_keys={"schema_version","amount","currency","instrument","side","quantity","account_scope","broker","server",
        "observed_at","received_at","source","snapshot_id","calculation_basis","quality_status","freshness_status"}
    if not isinstance(margin,dict) or set(margin)!=margin_keys or margin.get("schema_version")!="broker-margin-estimate/0.1.0":
        raise ValueError("candidate_margin_requirement must be a complete broker margin evidence object")
    margin_observed,margin_received=stamp(margin["observed_at"]),stamp(margin["received_at"])
    if (margin_observed>margin_received or margin_received>cutoff or (cutoff-margin_observed).total_seconds()>risk_age
        or max(observed_set+[margin_observed])-min(observed_set+[margin_observed])>timedelta(seconds=risk_skew)):
        raise ValueError("broker margin estimate is stale, future-dated, or outside risk snapshot skew")
    if (margin["currency"]!=snapshots["account"].account_currency
        or margin["instrument"]!=proposal.symbol
        or margin["side"]!={"LONG":"BUY","SHORT":"SELL"}.get(proposal.side)
        or any(margin[key]!=getattr(account_env,key) for key in ("account_scope","broker","server"))):
        raise ValueError("broker margin estimate currency, candidate, or account identity mismatch")
    for key in ("source","snapshot_id","calculation_basis"):
        if not isinstance(margin[key],str) or not margin[key].strip():raise ValueError("broker margin estimate provenance is missing")
    typed_margin=BrokerMarginEstimate(amount=_decimal(margin["amount"],"candidate margin amount"),currency=margin["currency"],
        instrument=margin["instrument"],side=margin["side"],quantity=_decimal(margin["quantity"],"margin estimate quantity"),
        account_scope=margin["account_scope"],broker=margin["broker"],server=margin["server"],observed_at=margin["observed_at"],
        received_at=margin["received_at"],source=margin["source"],snapshot_id=margin["snapshot_id"],
        calculation_basis=margin["calculation_basis"],quality_status=margin["quality_status"],freshness_status=margin["freshness_status"])
    if typed_margin.amount<0 or typed_margin.quantity<=0 or typed_margin.calculation_basis!=raw["margin_calculation_basis"]:
        raise ValueError("broker margin estimate amount, quantity, or calculation basis is invalid")
    return {
        "account_state_policy": AccountStateRiskPolicy(
            _decimal(account_policy["max_margin_used_fraction_of_equity"], "max margin fraction"),
            _decimal(account_policy["min_free_margin"], "minimum free margin"),
            _decimal(account_policy.get("min_margin_level_percent"), "minimum margin level", optional=True)),
        "daily_loss_policy": DailyLossPolicy(_decimal(daily_policy["max_loss_fraction"], "max daily loss fraction"),
            _decimal(daily_policy.get("max_loss_amount"), "max daily loss amount", optional=True)),
        "drawdown_policy": DrawdownPolicy(_decimal(drawdown_policy["max_drawdown_fraction"], "max drawdown fraction"),
            _decimal(drawdown_policy.get("max_drawdown_amount"), "max drawdown amount", optional=True)),
        "transaction_cost_policy": TransactionCostPolicy(
            _decimal(cost_policy["max_spread_price"], "maximum spread"),
            _decimal(cost_policy.get("max_slippage_price", "0"), "maximum slippage"),
            cost_policy.get("require_fresh_quote", True)),
        "quote_snapshot": quote,
        "aggregate_risk_instruments": {item.symbol: item for item in snapshots["instruments"]},
        "aggregate_risk_limit": _decimal(raw["aggregate_risk_limit"], "aggregate stop-risk limit"),
        "pending_orders_verified_absent": len(orders) == 0,
        "pending_orders": tuple(typed_pending_orders),
        "pending_order_max_age_seconds": pending_age,
        "projected_margin_policy": ProjectedMarginPolicy(
            _decimal(margin_policy["minimum_free_margin_after"], "minimum projected free margin"),
            _decimal(margin_policy.get("minimum_margin_level_percent_after"), "minimum projected margin level", optional=True)),
        "candidate_margin_requirement": typed_margin,
        "margin_calculation_basis": raw["margin_calculation_basis"],
        "margin_estimate_max_age_seconds": risk_age,
        "risk_profile": typed_profile,
        "risk_profile_approval_reference": typed_profile.approval_reference,
        "risk_profile_account_scope": typed_profile.account_scope,
        "risk_reference_store_path": str(local_path("risk_reference_store_path")),
        "circuit_breaker_store_path": str(local_path("circuit_breaker_store_path")),
        "capture_daily_baseline_if_missing": raw["capture_daily_baseline_if_missing"],
        "recorded_at": as_of,
    }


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
    resolve beside the wrapper. Complete typed risk control bundles are
    reconstructed; unknown or incomplete controls are rejected.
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
    optional = controls.get("optional_controls") or {}
    if optional:
        inputs.update(_pipeline_options(optional, controls_path=controls_path,
            snapshots=snapshots, as_of=as_of, proposal=controls["proposal"]))
    from .risk_input_bundle_validator import validate_candidate_risk_input_bundle
    validation = validate_candidate_risk_input_bundle(inputs, as_of=as_of, instrument=instrument)
    if validation.get("status") != "STRUCTURAL_PASS":
        raise ValueError("candidate risk snapshot bundle failed PIT validation: " + ",".join(validation.get("reason_codes", [])))
    return inputs
