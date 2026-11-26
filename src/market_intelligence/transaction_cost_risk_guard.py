"""Deterministic transaction-cost gate using explicit quote cost evidence.

Review-only. No spread estimation from absent data and no order execution.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any


@dataclass(frozen=True)
class TransactionCostPolicy:
    max_spread_price: Decimal
    max_slippage_price: Decimal = Decimal("0")
    require_fresh_quote: bool = True


@dataclass(frozen=True)
class TransactionCostResult:
    status: str
    reason_codes: tuple[str, ...]
    spread_price: Decimal | None
    spread_limit: Decimal | None
    slippage_allowance: Decimal | None
    quote_snapshot_id: str | None


def _decimal(value: Any) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return d if d.is_finite() else None


def assess_transaction_cost(quote: Any, policy: TransactionCostPolicy | None) -> TransactionCostResult | None:
    if policy is None:
        return None
    reasons: list[str] = []
    env = getattr(quote, "envelope", None)
    spread = _decimal(getattr(quote, "spread_price", None))
    limit = _decimal(policy.max_spread_price)
    slippage = _decimal(policy.max_slippage_price)
    if env is None:
        reasons.append("QUOTE_ENVELOPE_REQUIRED")
    else:
        if env.quality_status != "VALID":
            reasons.append("QUOTE_QUALITY_INVALID")
        if policy.require_fresh_quote and env.freshness_status != "FRESH":
            reasons.append("QUOTE_NOT_FRESH")
    if spread is None or spread < 0:
        reasons.append("SPREAD_VALUE_INVALID")
    if limit is None or limit < 0:
        reasons.append("SPREAD_POLICY_INVALID")
    if slippage is None or slippage < 0:
        reasons.append("SLIPPAGE_POLICY_INVALID")
    if not reasons and spread > limit:
        reasons.append("SPREAD_LIMIT_BREACHED")
    return TransactionCostResult(
        "BLOCKED" if reasons else "PASS_TRANSACTION_COST_REVIEW",
        tuple(reasons), spread, limit, slippage,
        getattr(env, "snapshot_id", None) if env is not None else None,
    )
