"""Fail-closed portfolio exposure gate for candidate sizing results (no execution)."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

@dataclass(frozen=True)
class PortfolioExposurePolicy:
    max_open_positions: int
    max_same_symbol_positions: int
    max_same_symbol_volume: Decimal
    require_stop_for_existing_positions: bool = True
    max_total_open_volume: Decimal | None = None

@dataclass(frozen=True)
class PortfolioExposureResult:
    status: str
    reason_codes: tuple[str, ...]
    existing_position_count: int | None
    same_symbol_position_count: int | None
    same_symbol_volume: Decimal | None
    candidate_volume: Decimal | None
    symbol: str
    total_existing_volume: Decimal | None = None
    total_candidate_volume: Decimal | None = None
    execution_authorized: bool = False

def countable_snapshot(snapshot: Any) -> bool:
    return snapshot is not None and getattr(snapshot, "query_status", None) == "SUCCESS" and getattr(snapshot, "coverage", None) == "COMPLETE"


def assess_portfolio_exposure(snapshot: Any, sizing_result: Any, policy: PortfolioExposurePolicy, *, symbol: str) -> PortfolioExposureResult:
    """Check candidate against declared count/volume limits; unknown exposure blocks."""
    reasons=[]
    if snapshot is None or snapshot.query_status != "SUCCESS" or snapshot.coverage != "COMPLETE":
        reasons.append("OPEN_POSITION_EXPOSURE_INCOMPLETE")
    env=getattr(snapshot,"envelope",None)
    if env is None or env.quality_status != "VALID" or env.freshness_status != "FRESH":
        reasons.append("OPEN_POSITION_SNAPSHOT_NOT_VALID_AND_FRESH")
    if not isinstance(symbol,str) or not symbol.strip():
        reasons.append("CANDIDATE_SYMBOL_INVALID")
    candidate=getattr(sizing_result,"candidate_volume",None)
    if getattr(sizing_result,"status",None)!="SIZED_CANDIDATE" or not isinstance(candidate,Decimal) or not candidate.is_finite() or candidate<=0:
        reasons.append("CANDIDATE_SIZE_NOT_VALID")
    if not isinstance(policy.max_open_positions,int) or isinstance(policy.max_open_positions,bool) or policy.max_open_positions<1:
        reasons.append("POLICY_MAX_OPEN_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_positions,int) or isinstance(policy.max_same_symbol_positions,bool) or policy.max_same_symbol_positions<1:
        reasons.append("POLICY_MAX_SYMBOL_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_volume,Decimal) or not policy.max_same_symbol_volume.is_finite() or policy.max_same_symbol_volume<=0:
        reasons.append("POLICY_SYMBOL_VOLUME_LIMIT_INVALID")
    total_limit = policy.max_total_open_volume
    if total_limit is not None and (not isinstance(total_limit, Decimal) or not total_limit.is_finite() or total_limit <= 0):
        reasons.append("POLICY_TOTAL_VOLUME_LIMIT_INVALID")
    positions=getattr(snapshot,"positions",()) if snapshot is not None else ()
    if countable_snapshot(snapshot):
        positions = tuple(positions)
        declared_count = getattr(snapshot, "positions_count", None)
        if declared_count is not None and declared_count != len(positions):
            reasons.append("POSITION_COUNT_MISMATCH")
        tickets = [getattr(p, "ticket", None) for p in positions]
        nonblank_tickets = [t for t in tickets if t is not None]
        try:
            duplicate_tickets = len(nonblank_tickets) != len(set(nonblank_tickets))
        except TypeError:
            duplicate_tickets = True
        if duplicate_tickets:
            reasons.append("DUPLICATE_POSITION_TICKETS_OR_UNHASHABLE_TICKET")
        if any(not isinstance(getattr(p, "symbol", None), str) or not getattr(p, "symbol", "").strip() for p in positions):
            reasons.append("EXISTING_POSITION_SYMBOL_INVALID")
    count=len(positions) if not reasons else None
    normalized_symbol = symbol.strip().upper() if isinstance(symbol, str) else ""
    same_count=sum(1 for p in positions if isinstance(getattr(p,"symbol",None),str) and p.symbol.strip().upper()==normalized_symbol) if count is not None else None
    same_volume=sum((p.volume for p in positions if isinstance(getattr(p,"symbol",None),str) and p.symbol.strip().upper()==normalized_symbol and isinstance(getattr(p,"volume",None),Decimal)),Decimal("0")) if count is not None else None
    total_volume=sum((p.volume for p in positions if isinstance(getattr(p,"volume",None),Decimal)),Decimal("0")) if count is not None else None
    if count is not None and isinstance(candidate, Decimal) and candidate.is_finite() and candidate > 0:
        if policy.require_stop_for_existing_positions and any(getattr(p, "stop_loss_status", "UNKNOWN") != "SET" for p in positions):
            reasons.append("EXISTING_POSITION_STOP_MISSING_OR_UNKNOWN")
        if any(getattr(p, "missing_fields", ()) for p in positions):
            reasons.append("EXISTING_POSITION_RECORD_INCOMPLETE")
        if any(not isinstance(getattr(p, "volume", None), Decimal) or not getattr(p, "volume", Decimal("0")).is_finite() or getattr(p, "volume", Decimal("0")) <= 0 for p in positions):
            reasons.append("EXISTING_POSITION_VOLUME_INVALID")
        if count>=policy.max_open_positions: reasons.append("MAX_OPEN_POSITIONS_REACHED")
        if same_count>=policy.max_same_symbol_positions: reasons.append("MAX_SAME_SYMBOL_POSITIONS_REACHED")
        if same_volume+candidate>policy.max_same_symbol_volume: reasons.append("MAX_SAME_SYMBOL_VOLUME_EXCEEDED")
        if total_limit is not None and isinstance(total_volume, Decimal) and total_volume+candidate>total_limit:
            reasons.append("MAX_TOTAL_OPEN_VOLUME_EXCEEDED")
    status="BLOCKED" if reasons else "PASS_FOR_RISK_REVIEW"
    return PortfolioExposureResult(status,tuple(sorted(set(reasons))),count,same_count,same_volume,candidate,symbol.upper() if isinstance(symbol,str) else "",total_volume,(total_volume+candidate if total_volume is not None and isinstance(candidate,Decimal) and candidate.is_finite() else None)
