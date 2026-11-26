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
    """Check count/volume limits; malformed exposure fails closed without unsafe aggregation."""
    reasons=[]
    if snapshot is None or getattr(snapshot, "query_status", None) != "SUCCESS" or getattr(snapshot, "coverage", None) != "COMPLETE": reasons.append("OPEN_POSITION_EXPOSURE_INCOMPLETE")
    env=getattr(snapshot,"envelope",None)
    if env is None or getattr(env,"quality_status",None)!="VALID" or getattr(env,"freshness_status",None)!="FRESH": reasons.append("OPEN_POSITION_SNAPSHOT_NOT_VALID_AND_FRESH")
    if not isinstance(symbol,str) or not symbol.strip(): reasons.append("CANDIDATE_SYMBOL_INVALID")
    candidate=getattr(sizing_result,"candidate_volume",None)
    candidate_valid=getattr(sizing_result,"status",None)=="SIZED_CANDIDATE" and isinstance(candidate,Decimal) and candidate.is_finite() and candidate>0
    if not candidate_valid: reasons.append("CANDIDATE_SIZE_NOT_VALID")
    if not isinstance(policy.max_open_positions,int) or isinstance(policy.max_open_positions,bool) or policy.max_open_positions<1: reasons.append("POLICY_MAX_OPEN_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_positions,int) or isinstance(policy.max_same_symbol_positions,bool) or policy.max_same_symbol_positions<1: reasons.append("POLICY_MAX_SYMBOL_POSITIONS_INVALID")
    if not isinstance(policy.max_same_symbol_volume,Decimal) or not policy.max_same_symbol_volume.is_finite() or policy.max_same_symbol_volume<=0: reasons.append("POLICY_SYMBOL_VOLUME_LIMIT_INVALID")
    total_limit=policy.max_total_open_volume
    if total_limit is not None and (not isinstance(total_limit,Decimal) or not total_limit.is_finite() or total_limit<=0): reasons.append("POLICY_TOTAL_VOLUME_LIMIT_INVALID")
    positions=getattr(snapshot,"positions",()) if snapshot is not None else ()
    valid_snapshot=countable_snapshot(snapshot)
    if valid_snapshot:
        try: positions=tuple(positions)
        except TypeError: positions=(); reasons.append("POSITION_LIST_INVALID")
        declared=getattr(snapshot,"positions_count",None)
        if declared is not None and (not isinstance(declared,int) or isinstance(declared,bool) or declared!=len(positions)): reasons.append("POSITION_COUNT_MISMATCH")
        tickets=[getattr(p,"ticket",None) for p in positions]; nonblank=[t for t in tickets if t is not None]
        try: duplicate=len(nonblank)!=len(set(nonblank))
        except TypeError: duplicate=True
        if duplicate: reasons.append("DUPLICATE_POSITION_TICKETS_OR_UNHASHABLE_TICKET")
        if any(not isinstance(getattr(p,"symbol",None),str) or not p.symbol.strip() for p in positions): reasons.append("EXISTING_POSITION_SYMBOL_INVALID")
        if any(getattr(p,"missing_fields",()) for p in positions): reasons.append("EXISTING_POSITION_RECORD_INCOMPLETE")
        volumes=[getattr(p,"volume",None) for p in positions]
        volume_valid=all(isinstance(v,Decimal) and v.is_finite() and v>0 for v in volumes)
        if not volume_valid: reasons.append("EXISTING_POSITION_VOLUME_INVALID")
        if policy.require_stop_for_existing_positions and any(getattr(p,"stop_loss_status","UNKNOWN")!="SET" for p in positions): reasons.append("EXISTING_POSITION_STOP_MISSING_OR_UNKNOWN")
    else: positions=(); volumes=[]; volume_valid=False
    if valid_snapshot and 'volumes' not in locals(): volumes=[getattr(p,"volume",None) for p in positions]; volume_valid=all(isinstance(v,Decimal) and v.is_finite() and v>0 for v in volumes)
    aggregate_valid=valid_snapshot and volume_valid
    count=len(positions) if valid_snapshot else None
    normalized=symbol.strip().upper() if isinstance(symbol,str) else ""
    same_positions=[p for p in positions if isinstance(getattr(p,"symbol",None),str) and p.symbol.strip().upper()==normalized] if aggregate_valid else []
    same_count=len(same_positions) if aggregate_valid else None
    same_volume=sum((p.volume for p in same_positions),Decimal("0")) if aggregate_valid else None
    total_volume=sum(volumes,Decimal("0")) if aggregate_valid else None
    if aggregate_valid and candidate_valid and not any(r.startswith("POLICY_") for r in reasons):
        if count>=policy.max_open_positions: reasons.append("MAX_OPEN_POSITIONS_REACHED")
        if same_count>=policy.max_same_symbol_positions: reasons.append("MAX_SAME_SYMBOL_POSITIONS_REACHED")
        if same_volume+candidate>policy.max_same_symbol_volume: reasons.append("MAX_SAME_SYMBOL_VOLUME_EXCEEDED")
        if total_limit is not None and total_volume+candidate>total_limit: reasons.append("MAX_TOTAL_OPEN_VOLUME_EXCEEDED")
    status="BLOCKED" if reasons else "PASS_FOR_RISK_REVIEW"
    total_candidate=total_volume+candidate if aggregate_valid and candidate_valid else None
    return PortfolioExposureResult(status,tuple(sorted(set(reasons))),count,same_count,same_volume,candidate if candidate_valid else None,normalized,total_volume,total_candidate)
