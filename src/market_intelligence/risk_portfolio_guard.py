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

@dataclass(frozen=True)
class PortfolioExposureResult:
    status: str
    reason_codes: tuple[str, ...]
    existing_position_count: int | None
    same_symbol_position_count: int | None
    same_symbol_volume: Decimal | None
    candidate_volume: Decimal | None
    symbol: str
    execution_authorized: bool = False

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
    if getattr(sizing_result,"status",None)!="SIZED_CANDIDATE" or candidate is None or candidate<=0:
        reasons.append("CANDIDATE_SIZE_NOT_VALID")
    if not isinstance(policy.max_open_positions,int) or isinstance(policy.max_open_positions,bool) or policy.max_open_positions<1:
        reasons.append("POLICY_MAX_OPEN_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_positions,int) or isinstance(policy.max_same_symbol_positions,bool) or policy.max_same_symbol_positions<1:
        reasons.append("POLICY_MAX_SYMBOL_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_volume,Decimal) or policy.max_same_symbol_volume<=0:
        reasons.append("POLICY_SYMBOL_VOLUME_LIMIT_INVALID")
    positions=getattr(snapshot,"positions",()) if snapshot is not None else ()
    count=len(positions) if not reasons else None
    same_count=sum(1 for p in positions if getattr(p,"symbol",None)==symbol) if count is not None else None
    same_volume=sum((p.volume for p in positions if getattr(p,"symbol",None)==symbol and isinstance(p.volume,Decimal)),Decimal("0")) if count is not None else None
    if count is not None and candidate is not None:
        if policy.require_stop_for_existing_positions and any(getattr(p, "stop_loss_status", "UNKNOWN") != "SET" for p in positions):
            reasons.append("EXISTING_POSITION_STOP_MISSING_OR_UNKNOWN")
        if any(getattr(p, "missing_fields", ()) for p in positions):
            reasons.append("EXISTING_POSITION_RECORD_INCOMPLETE")
        if any(not isinstance(getattr(p, "volume", None), Decimal) or getattr(p, "volume", Decimal("0")) <= 0 for p in positions):
            reasons.append("EXISTING_POSITION_VOLUME_INVALID")
        if count>=policy.max_open_positions: reasons.append("MAX_OPEN_POSITIONS_REACHED")
        if same_count>=policy.max_same_symbol_positions: reasons.append("MAX_SAME_SYMBOL_POSITIONS_REACHED")
        if same_volume+candidate>policy.max_same_symbol_volume: reasons.append("MAX_SAME_SYMBOL_VOLUME_EXCEEDED")
    status="BLOCKED" if reasons else "PASS_FOR_RISK_REVIEW"
    return PortfolioExposureResult(status,tuple(sorted(set(reasons))),count,same_count,same_volume,candidate,symbol.upper() if isinstance(symbol,str) else "")
