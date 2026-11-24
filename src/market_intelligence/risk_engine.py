"""Deterministic candidate position sizing; no broker, storage, or execution access."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_FLOOR, localcontext
from typing import Literal

from .risk_snapshots import AccountSnapshot, InstrumentRiskSnapshot


SizingStatus = Literal["SIZED_CANDIDATE", "REJECTED", "INSUFFICIENT_DATA"]


@dataclass(frozen=True)
class RiskPolicy:
    policy_id: str
    version: str
    risk_fraction: Decimal
    account_scope: str
    valid_from: str
    valid_until: str
    approval_reference: str


@dataclass(frozen=True)
class TradeProposal:
    proposal_id: str
    symbol: str
    side: Literal["LONG", "SHORT"]
    entry_price: Decimal
    stop_price: Decimal
    round_turn_cost_buffer_account_currency_per_lot: Decimal
    cost_buffer_basis: str
    proposed_at: str


@dataclass(frozen=True)
class PositionSizingResult:
    status: SizingStatus
    reason_codes: tuple[str, ...]
    policy_id: str
    policy_version: str
    policy_account_scope: str
    policy_valid_from: str
    policy_valid_until: str
    policy_approval_reference: str
    proposed_at: str
    proposal_id: str
    account_snapshot_id: str
    instrument_snapshot_id: str
    account_currency: str | None
    risk_budget: Decimal | None
    stop_distance: Decimal | None
    price_loss_per_lot: Decimal | None
    total_loss_per_lot: Decimal | None
    raw_volume: Decimal | None
    candidate_volume: Decimal | None
    estimated_loss_at_candidate: Decimal | None
    budget_utilization: Decimal | None
    volume_min: Decimal | None
    volume_max: Decimal | None
    volume_step: Decimal | None
    calculation_version: str = "1"


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _decimal(value: object) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return number if number.is_finite() else None



def _aware_utc(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _result(
    status: SizingStatus,
    reasons: list[str],
    policy: RiskPolicy,
    proposal: TradeProposal,
    account: AccountSnapshot,
    instrument: InstrumentRiskSnapshot,
    **values: Decimal | None,
) -> PositionSizingResult:
    return PositionSizingResult(
        status=status,
        reason_codes=tuple(sorted(set(reasons))),
        policy_id=policy.policy_id,
        policy_version=policy.version,
        policy_account_scope=policy.account_scope,
        policy_valid_from=policy.valid_from,
        policy_valid_until=policy.valid_until,
        policy_approval_reference=policy.approval_reference,
        proposed_at=proposal.proposed_at,
        proposal_id=proposal.proposal_id,
        account_snapshot_id=account.envelope.snapshot_id,
        instrument_snapshot_id=instrument.envelope.snapshot_id,
        account_currency=account.account_currency,
        risk_budget=values.get("risk_budget"),
        stop_distance=values.get("stop_distance"),
        price_loss_per_lot=values.get("price_loss_per_lot"),
        total_loss_per_lot=values.get("total_loss_per_lot"),
        raw_volume=values.get("raw_volume"),
        candidate_volume=values.get("candidate_volume"),
        estimated_loss_at_candidate=values.get("estimated_loss_at_candidate"),
        budget_utilization=values.get("budget_utilization"),
        volume_min=instrument.volume_min,
        volume_max=instrument.volume_max,
        volume_step=instrument.volume_step,
    )


def calculate_candidate_position_size(
    account: AccountSnapshot,
    instrument: InstrumentRiskSnapshot,
    policy: RiskPolicy,
    proposal: TradeProposal,
) -> PositionSizingResult:
    """Calculate a conservative candidate size from two immutable snapshots.

    This function is deliberately pure. It does not evaluate open exposure,
    margin, portfolio limits, daily loss, drawdown, spread, or execution.
    """
    reasons: list[str] = []

    if not _nonblank(policy.policy_id) or not _nonblank(policy.version):
        reasons.append("RISK_POLICY_ID_OR_VERSION_MISSING")
    if not _nonblank(policy.approval_reference):
        reasons.append("RISK_POLICY_APPROVAL_REFERENCE_MISSING")
    if not _nonblank(policy.account_scope):
        reasons.append("RISK_POLICY_ACCOUNT_SCOPE_MISSING")
    if not _nonblank(proposal.proposed_at):
        reasons.append("PROPOSAL_TIMESTAMP_MISSING_OR_INVALID")
    policy_start = _aware_utc(policy.valid_from)
    policy_end = _aware_utc(policy.valid_until)
    proposed_at = _aware_utc(proposal.proposed_at)
    if policy_start is None or policy_end is None:
        reasons.append("RISK_POLICY_VALIDITY_WINDOW_MISSING_OR_INVALID")
    elif policy_start >= policy_end:
        reasons.append("RISK_POLICY_VALIDITY_WINDOW_INVALID")
    if proposed_at is None:
        reasons.append("PROPOSAL_TIMESTAMP_MISSING_OR_INVALID")
    elif policy_start is not None and policy_end is not None:
        if proposed_at < policy_start:
            reasons.append("RISK_POLICY_NOT_YET_VALID")
        elif proposed_at >= policy_end:
            reasons.append("RISK_POLICY_EXPIRED")
    if _nonblank(policy.account_scope) and policy.account_scope != account.envelope.account_scope:
        reasons.append("RISK_POLICY_ACCOUNT_SCOPE_MISMATCH")
    risk_fraction = _decimal(policy.risk_fraction)
    if risk_fraction is None:
        reasons.append("RISK_FRACTION_MISSING_OR_INVALID")
    elif risk_fraction <= 0 or risk_fraction > 1:
        reasons.append("RISK_FRACTION_OUT_OF_RANGE")

    if account.envelope.quality_status != "VALID":
        reasons.append("ACCOUNT_SNAPSHOT_NOT_VALID")
    if account.envelope.freshness_status != "FRESH":
        reasons.append("ACCOUNT_SNAPSHOT_NOT_FRESH")
    if instrument.envelope.quality_status != "VALID":
        reasons.append("INSTRUMENT_SNAPSHOT_NOT_VALID")
    if instrument.envelope.freshness_status != "FRESH":
        reasons.append("INSTRUMENT_SNAPSHOT_NOT_FRESH")

    identity = (
        account.envelope.broker,
        account.envelope.server,
        account.envelope.account_scope,
    )
    instrument_identity = (
        instrument.envelope.broker,
        instrument.envelope.server,
        instrument.envelope.account_scope,
    )
    if identity != instrument_identity:
        reasons.append("SNAPSHOT_IDENTITY_MISMATCH")

    if not _nonblank(proposal.proposal_id):
        reasons.append("PROPOSAL_ID_MISSING")
    if not _nonblank(proposal.symbol) or proposal.symbol != instrument.symbol:
        reasons.append("PROPOSAL_INSTRUMENT_MISMATCH")
    if proposal.side not in ("LONG", "SHORT"):
        reasons.append("UNSUPPORTED_TRADE_SIDE")

    equity = _decimal(account.equity)
    entry = _decimal(proposal.entry_price)
    stop = _decimal(proposal.stop_price)
    tick_size = _decimal(instrument.trade_tick_size)
    loss_tick_value = _decimal(instrument.trade_tick_value_loss)
    cost_buffer = _decimal(proposal.round_turn_cost_buffer_account_currency_per_lot)
    volume_min = _decimal(instrument.volume_min)
    volume_max = _decimal(instrument.volume_max)
    volume_step = _decimal(instrument.volume_step)

    if equity is None:
        reasons.append("ACCOUNT_EQUITY_MISSING_OR_INVALID")
    elif equity <= 0:
        reasons.append("ACCOUNT_EQUITY_NONPOSITIVE")
    if not isinstance(account.account_currency, str) or not account.account_currency.strip():
        reasons.append("ACCOUNT_CURRENCY_MISSING")
    if entry is None or stop is None:
        reasons.append("ENTRY_OR_STOP_MISSING_OR_INVALID")
    if tick_size is None:
        reasons.append("TICK_SIZE_MISSING_OR_INVALID")
    elif tick_size <= 0:
        reasons.append("TICK_SIZE_NONPOSITIVE")
    if loss_tick_value is None:
        reasons.append("LOSS_TICK_VALUE_MISSING_OR_INVALID")
    elif loss_tick_value <= 0:
        reasons.append("LOSS_TICK_VALUE_NONPOSITIVE")
    if cost_buffer is None:
        reasons.append("COST_BUFFER_MISSING_OR_INVALID")
    elif cost_buffer < 0:
        reasons.append("COST_BUFFER_NEGATIVE")
    if not _nonblank(proposal.cost_buffer_basis):
        reasons.append("COST_BUFFER_BASIS_MISSING")
    if volume_min is None:
        reasons.append("VOLUME_MIN_MISSING_OR_INVALID")
    elif volume_min <= 0:
        reasons.append("VOLUME_MIN_NONPOSITIVE")
    if volume_max is None:
        reasons.append("VOLUME_MAX_MISSING_OR_INVALID")
    elif volume_max <= 0:
        reasons.append("VOLUME_MAX_NONPOSITIVE")
    if volume_step is None:
        reasons.append("VOLUME_STEP_MISSING_OR_INVALID")
    elif volume_step <= 0:
        reasons.append("VOLUME_STEP_NONPOSITIVE")

    if (account.account_currency and instrument.tick_value_currency
            and account.account_currency != instrument.tick_value_currency):
        reasons.append("TICK_VALUE_CURRENCY_MISMATCH")
    expected_unit = (
        f"{account.account_currency}_PER_TICK_PER_LOT"
        if account.account_currency else None
    )
    if not instrument.tick_value_unit or instrument.tick_value_unit != expected_unit:
        reasons.append("TICK_VALUE_UNIT_UNVERIFIED")

    if (volume_min is not None and volume_max is not None
            and volume_step is not None and volume_min > volume_max):
        reasons.append("BROKER_VOLUME_GRID_INVALID")

    if reasons:
        status: SizingStatus = (
            "REJECTED" if any(code in reasons for code in (
                "RISK_FRACTION_OUT_OF_RANGE",
                "ACCOUNT_EQUITY_NONPOSITIVE",
                "COST_BUFFER_NEGATIVE",
                "BROKER_VOLUME_GRID_INVALID",
                "VOLUME_MIN_NONPOSITIVE",
                "VOLUME_MAX_NONPOSITIVE",
                "VOLUME_STEP_NONPOSITIVE",
                "PROPOSAL_INSTRUMENT_MISMATCH",
                "UNSUPPORTED_TRADE_SIDE",
                "RISK_POLICY_VALIDITY_WINDOW_INVALID",
                "RISK_POLICY_NOT_YET_VALID",
                "RISK_POLICY_EXPIRED",
                "RISK_POLICY_ACCOUNT_SCOPE_MISMATCH",
            )) else "INSUFFICIENT_DATA"
        )
        return _result(status, reasons, policy, proposal, account, instrument)

    assert equity is not None and risk_fraction is not None
    assert entry is not None and stop is not None
    assert tick_size is not None and loss_tick_value is not None
    assert cost_buffer is not None
    assert volume_min is not None and volume_max is not None and volume_step is not None

    if proposal.side == "LONG" and stop >= entry:
        return _result("REJECTED", ["STOP_NOT_BELOW_ENTRY_FOR_LONG"],
                       policy, proposal, account, instrument)
    if proposal.side == "SHORT" and stop <= entry:
        return _result("REJECTED", ["STOP_NOT_ABOVE_ENTRY_FOR_SHORT"],
                       policy, proposal, account, instrument)

    if volume_max < volume_min:
        return _result("REJECTED", ["BROKER_VOLUME_GRID_INVALID"],
                       policy, proposal, account, instrument)

    try:
        with localcontext() as context:
            context.prec = 50
            stop_distance = abs(entry - stop)
            risk_budget = equity * risk_fraction
            price_loss_per_lot = (stop_distance / tick_size) * loss_tick_value
            total_loss_per_lot = price_loss_per_lot + cost_buffer
            if (not total_loss_per_lot.is_finite()
                    or total_loss_per_lot <= 0
                    or not risk_budget.is_finite()
                    or risk_budget <= 0):
                return _result("REJECTED", ["NONPOSITIVE_OR_NONFINITE_RISK_RESULT"],
                               policy, proposal, account, instrument)

            raw_volume = risk_budget / total_loss_per_lot
            if raw_volume < volume_min:
                return _result(
                    "REJECTED", ["MINIMUM_VOLUME_EXCEEDS_RISK_BUDGET"],
                    policy, proposal, account, instrument,
                    risk_budget=risk_budget, stop_distance=stop_distance,
                    price_loss_per_lot=price_loss_per_lot,
                    total_loss_per_lot=total_loss_per_lot,
                    raw_volume=raw_volume,
                )

            max_grid_steps = ((volume_max - volume_min) / volume_step).to_integral_value(
                rounding=ROUND_FLOOR
            )
            max_valid_volume = volume_min + max_grid_steps * volume_step
            desired_steps = ((raw_volume - volume_min) / volume_step).to_integral_value(
                rounding=ROUND_FLOOR
            )
            candidate = volume_min + desired_steps * volume_step
            candidate = min(candidate, max_valid_volume)
            if candidate < volume_min or candidate <= 0:
                return _result("REJECTED", ["NO_VALID_VOLUME_ON_BROKER_GRID"],
                               policy, proposal, account, instrument)

            estimated_loss = total_loss_per_lot * candidate
            if not estimated_loss.is_finite() or estimated_loss > risk_budget:
                return _result("REJECTED", ["CANDIDATE_EXCEEDS_RISK_BUDGET"],
                               policy, proposal, account, instrument)
            utilization = estimated_loss / risk_budget
            return _result(
                "SIZED_CANDIDATE", [], policy, proposal, account, instrument,
                risk_budget=risk_budget, stop_distance=stop_distance,
                price_loss_per_lot=price_loss_per_lot,
                total_loss_per_lot=total_loss_per_lot,
                raw_volume=raw_volume, candidate_volume=candidate,
                estimated_loss_at_candidate=estimated_loss,
                budget_utilization=utilization,
            )
    except (ArithmeticError, InvalidOperation, OverflowError):
        return _result("REJECTED", ["DECIMAL_CALCULATION_FAILURE"],
                       policy, proposal, account, instrument)
