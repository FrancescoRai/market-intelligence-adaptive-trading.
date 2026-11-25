"""Conservative stop-risk aggregation for open positions and one sized candidate.

This is a pure calculation. It does not estimate margin, pending-order risk,
correlations, conversions, or execution. Missing required evidence fails closed.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext
from typing import Mapping

from .risk_snapshots import AccountSnapshot, InstrumentRiskSnapshot, OpenPositionExposureSnapshot


@dataclass(frozen=True)
class PortfolioStopRiskResult:
    status: str
    reason_codes: tuple[str, ...]
    account_snapshot_id: str
    exposure_snapshot_id: str
    instrument_snapshot_ids: tuple[str, ...]
    equity: Decimal | None
    open_stop_risk: Decimal | None
    candidate_risk: Decimal | None
    combined_stop_risk: Decimal | None
    risk_limit_amount: Decimal | None
    combined_risk_fraction: Decimal | None
    calculation_version: str = "1"


def _d(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        v = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return v if v.is_finite() else None


def evaluate_portfolio_stop_risk(
    account: AccountSnapshot,
    exposure: OpenPositionExposureSnapshot,
    instruments: Mapping[str, InstrumentRiskSnapshot],
    *,
    candidate_risk: Decimal,
    max_combined_risk_fraction: Decimal,
    pending_orders_verified_absent: bool = False,
) -> PortfolioStopRiskResult:
    reasons = []
    a, e = account.envelope, exposure.envelope
    equity = _d(account.equity)
    candidate = _d(candidate_risk)
    limit_fraction = _d(max_combined_risk_fraction)

    if a.quality_status != "VALID" or a.freshness_status != "FRESH":
        reasons.append("ACCOUNT_NOT_VALID_AND_FRESH")
    if e.quality_status != "VALID" or e.freshness_status != "FRESH":
        reasons.append("EXPOSURE_NOT_VALID_AND_FRESH")
    if (a.broker, a.server, a.account_scope) != (e.broker, e.server, e.account_scope):
        reasons.append("ACCOUNT_IDENTITY_MISMATCH")
    if exposure.query_status != "SUCCESS" or exposure.coverage != "COMPLETE":
        reasons.append("POSITIONS_COVERAGE_INCOMPLETE")
    if exposure.positions_count is None or exposure.positions_count != len(exposure.positions):
        reasons.append("POSITIONS_COUNT_MISMATCH")
    if not pending_orders_verified_absent:
        reasons.append("PENDING_ORDER_RISK_NOT_VERIFIED")
    if equity is None or equity <= 0:
        reasons.append("EQUITY_INVALID")
    if candidate is None or candidate < 0:
        reasons.append("CANDIDATE_RISK_INVALID")
    if limit_fraction is None or limit_fraction <= 0 or limit_fraction > 1:
        reasons.append("PORTFOLIO_RISK_LIMIT_INVALID")

    risks = []
    used_ids = []
    seen_tickets = set()
    position_data_errors = False
    for p in exposure.positions:
        if p.missing_fields or not p.ticket or not p.symbol or p.side not in {"LONG", "SHORT"}:
            reasons.append("POSITION_DATA_INCOMPLETE")
            position_data_errors = True
            continue
        if p.ticket in seen_tickets:
            reasons.append("POSITION_TICKET_DUPLICATE")
            position_data_errors = True
            continue
        seen_tickets.add(p.ticket)
        if p.stop_loss_status != "SET" or p.stop_loss is None:
            reasons.append("POSITION_STOP_UNVERIFIED")
            position_data_errors = True
            continue
        if p.price_current is None or p.volume is None or p.volume <= 0:
            reasons.append("POSITION_PRICE_OR_VOLUME_INVALID")
            position_data_errors = True
            continue
        if (p.side == "LONG" and p.stop_loss >= p.price_current) or (p.side == "SHORT" and p.stop_loss <= p.price_current):
            reasons.append("POSITION_STOP_NOT_PROTECTIVE")
            position_data_errors = True
            continue
        inst = instruments.get(p.symbol)
        if inst is None:
            reasons.append("INSTRUMENT_SNAPSHOT_MISSING")
            position_data_errors = True
            continue
        if inst.symbol != p.symbol:
            reasons.append("INSTRUMENT_SYMBOL_MISMATCH")
            position_data_errors = True
            continue
        ie = inst.envelope
        if ie.quality_status != "VALID" or ie.freshness_status != "FRESH":
            reasons.append("INSTRUMENT_NOT_VALID_AND_FRESH")
            position_data_errors = True
            continue
        if (ie.broker, ie.server, ie.account_scope) != (a.broker, a.server, a.account_scope):
            reasons.append("INSTRUMENT_IDENTITY_MISMATCH")
            position_data_errors = True
            continue
        tick_size, tick_value = _d(inst.trade_tick_size), _d(inst.trade_tick_value_loss)
        if tick_size is None or tick_value is None or tick_size <= 0 or tick_value <= 0:
            reasons.append("LOSS_TICK_DATA_INVALID")
            position_data_errors = True
            continue
        if inst.tick_value_currency != account.account_currency or inst.tick_value_unit != f"{account.account_currency}_PER_TICK_PER_LOT":
            reasons.append("TICK_VALUE_CURRENCY_OR_UNIT_UNVERIFIED")
            position_data_errors = True
            continue
        stop_distance = abs(p.price_current - p.stop_loss)
        with localcontext() as context:\n            context.prec = 50\n            risk = (stop_distance / tick_size) * tick_value * p.volume
        if not risk.is_finite() or risk < 0:
            reasons.append("POSITION_RISK_CALCULATION_INVALID")
            continue
        risks.append(risk)
        used_ids.append(ie.snapshot_id)

    open_risk = sum(risks, Decimal("0")) if not position_data_errors and len(risks) == len(exposure.positions) else None
    combined = open_risk + candidate if open_risk is not None and candidate is not None else None
    limit_amount = equity * limit_fraction if equity is not None and limit_fraction is not None else None
    combined_fraction = combined / equity if combined is not None and equity is not None and equity > 0 else None
    if combined is not None and limit_amount is not None and combined > limit_amount:
        reasons.append("COMBINED_STOP_RISK_LIMIT_EXCEEDED")
    status = "INSUFFICIENT_DATA" if reasons and any(code != "COMBINED_STOP_RISK_LIMIT_EXCEEDED" for code in reasons) else ("BLOCKED" if reasons else "WITHIN_LIMIT")
    return PortfolioStopRiskResult(status, tuple(sorted(set(reasons))), a.snapshot_id, e.snapshot_id, tuple(sorted(set(used_ids))), equity, open_risk, candidate, combined, limit_amount, combined_fraction)


def evaluate_portfolio_stop_risk_from_sizing(
    account: AccountSnapshot,
    exposure: OpenPositionExposureSnapshot,
    instruments: Mapping[str, InstrumentRiskSnapshot],
    sizing_result,
    *,
    max_combined_risk_fraction: Decimal,
    pending_orders_verified_absent: bool = False,
) -> PortfolioStopRiskResult:
    """Bridge candidate sizing to portfolio aggregation without bypassing sizing status."""
    if getattr(sizing_result, "status", None) != "SIZED_CANDIDATE":
        return PortfolioStopRiskResult(
            status="INSUFFICIENT_DATA", reason_codes=("CANDIDATE_SIZING_NOT_APPROVED",),
            account_snapshot_id=account.envelope.snapshot_id,
            exposure_snapshot_id=exposure.envelope.snapshot_id,
            instrument_snapshot_ids=(), equity=_d(account.equity), open_stop_risk=None,
            candidate_risk=None, combined_stop_risk=None, risk_limit_amount=None,
            combined_risk_fraction=None,
        )
    candidate_risk = _d(getattr(sizing_result, "estimated_loss_at_candidate", None))
    if candidate_risk is None or candidate_risk <= 0:
        return PortfolioStopRiskResult(
            status="INSUFFICIENT_DATA", reason_codes=("CANDIDATE_SIZING_RISK_INVALID",),
            account_snapshot_id=account.envelope.snapshot_id,
            exposure_snapshot_id=exposure.envelope.snapshot_id,
            instrument_snapshot_ids=(), equity=_d(account.equity), open_stop_risk=None,
            candidate_risk=None, combined_stop_risk=None, risk_limit_amount=None,
            combined_risk_fraction=None,
        )
    if getattr(sizing_result, "account_snapshot_id", None) != account.envelope.snapshot_id:
        return PortfolioStopRiskResult(
            status="INSUFFICIENT_DATA", reason_codes=("CANDIDATE_ACCOUNT_SNAPSHOT_MISMATCH",),
            account_snapshot_id=account.envelope.snapshot_id,
            exposure_snapshot_id=exposure.envelope.snapshot_id,
            instrument_snapshot_ids=(), equity=_d(account.equity), open_stop_risk=None,
            candidate_risk=None, combined_stop_risk=None, risk_limit_amount=None,
            combined_risk_fraction=None,
        )
    return evaluate_portfolio_stop_risk(
        account, exposure, instruments, candidate_risk=candidate_risk,
        max_combined_risk_fraction=max_combined_risk_fraction,
        pending_orders_verified_absent=pending_orders_verified_absent,
    )


def portfolio_stop_risk_to_dict(result: PortfolioStopRiskResult) -> dict:
    """Stable JSON-friendly diagnostics; Decimal values are serialized as strings."""
    return {
        "schema_version": "portfolio-stop-risk-1",
        "status": result.status,
        "reason_codes": list(result.reason_codes),
        "account_snapshot_id": result.account_snapshot_id,
        "exposure_snapshot_id": result.exposure_snapshot_id,
        "instrument_snapshot_ids": list(result.instrument_snapshot_ids),
        "equity": str(result.equity) if result.equity is not None else None,
        "open_stop_risk": str(result.open_stop_risk) if result.open_stop_risk is not None else None,
        "candidate_risk": str(result.candidate_risk) if result.candidate_risk is not None else None,
        "combined_stop_risk": str(result.combined_stop_risk) if result.combined_stop_risk is not None else None,
        "risk_limit_amount": str(result.risk_limit_amount) if result.risk_limit_amount is not None else None,
        "combined_risk_fraction": str(result.combined_risk_fraction) if result.combined_risk_fraction is not None else None,
        "calculation_version": result.calculation_version,
    }
