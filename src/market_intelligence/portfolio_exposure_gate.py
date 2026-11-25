"""Fail-closed portfolio exposure snapshot gate (read-only, veto only)."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from dataclasses import dataclass

from .risk_snapshots import AccountSnapshot, OpenPositionExposureSnapshot


@dataclass(frozen=True)
class PortfolioExposureGateResult:
    status: str
    reason_codes: tuple[str, ...]
    account_snapshot_id: str
    exposure_snapshot_id: str
    checked_positions: int | None
    positions_with_stop: int | None
    margin_level_percent: Decimal | None


def review_portfolio_exposure(
    account: AccountSnapshot,
    exposure: OpenPositionExposureSnapshot,
    *,
    minimum_margin_level_percent: Decimal | None = None,
) -> PortfolioExposureGateResult:
    """Require complete, fresh, identity-matched snapshots and protective stops.

    This is a conservative precondition gate, not aggregate portfolio-risk
    calculation. It cannot estimate loss, correlations, pending-order exposure,
    or portfolio VaR. Missing data vetoes downstream review.
    """
    reasons: list[str] = []
    a, e = account.envelope, exposure.envelope
    if a.quality_status != "VALID" or a.freshness_status != "FRESH":
        reasons.append("ACCOUNT_SNAPSHOT_NOT_VALID_AND_FRESH")
    if e.quality_status != "VALID" or e.freshness_status != "FRESH":
        reasons.append("EXPOSURE_SNAPSHOT_NOT_VALID_AND_FRESH")
    if (a.broker, a.server, a.account_scope) != (e.broker, e.server, e.account_scope):
        reasons.append("SNAPSHOT_IDENTITY_MISMATCH")
    if exposure.query_status != "SUCCESS" or exposure.coverage != "COMPLETE":
        reasons.append("POSITION_QUERY_OR_COVERAGE_INCOMPLETE")
    positions = exposure.positions
    if exposure.positions_count is None or exposure.positions_count != len(positions):
        reasons.append("POSITION_COUNT_MISMATCH")
    seen_tickets: set[str] = set()
    for p in positions:
        if p.missing_fields:
            reasons.append("POSITION_FIELDS_INCOMPLETE")
        if not isinstance(p.ticket, str) or not p.ticket.strip():
            reasons.append("POSITION_TICKET_MISSING")
        elif p.ticket in seen_tickets:
            reasons.append("DUPLICATE_POSITION_TICKET")
        else:
            seen_tickets.add(p.ticket)
        if not isinstance(p.symbol, str) or not p.symbol.strip():
            reasons.append("POSITION_SYMBOL_MISSING")
        if p.side not in {"LONG", "SHORT"}:
            reasons.append("POSITION_SIDE_UNKNOWN")
        if p.stop_loss_status != "SET" or p.stop_loss is None:
            reasons.append("OPEN_POSITION_WITHOUT_VERIFIED_STOP")
        elif p.price_current is not None:
            # Compare with current price; breakeven/profit-lock stops may cross entry.
            if p.side == "LONG" and p.stop_loss >= p.price_current:
                reasons.append("LONG_STOP_NOT_BELOW_CURRENT_PRICE")
            elif p.side == "SHORT" and p.stop_loss <= p.price_current:
                reasons.append("SHORT_STOP_NOT_ABOVE_CURRENT_PRICE")
        else:
            reasons.append("POSITION_CURRENT_PRICE_UNAVAILABLE")
        if p.volume is None or p.volume <= 0:
            reasons.append("POSITION_VOLUME_INVALID")
    margin_level = account.margin_level_percent
    if minimum_margin_level_percent is not None:
        try:
            floor = Decimal(str(minimum_margin_level_percent))
        except (InvalidOperation, ValueError, TypeError):
            floor = Decimal("NaN")
        if not floor.is_finite() or floor <= 0:
            reasons.append("MARGIN_LEVEL_FLOOR_INVALID")
        elif margin_level is None:
            reasons.append("MARGIN_LEVEL_UNAVAILABLE")
        elif margin_level < floor:
            reasons.append("MARGIN_LEVEL_BELOW_POLICY_FLOOR")
    return PortfolioExposureGateResult(
        status="BLOCKED" if reasons else "REVIEWABLE",
        reason_codes=tuple(sorted(set(reasons))),
        account_snapshot_id=a.snapshot_id,
        exposure_snapshot_id=e.snapshot_id,
        checked_positions=len(positions) if exposure.query_status == "SUCCESS" else None,
        positions_with_stop=sum(1 for p in positions if p.stop_loss_status == "SET" and p.stop_loss is not None),
        margin_level_percent=margin_level,
    )
