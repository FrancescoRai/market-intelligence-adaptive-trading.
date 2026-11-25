"""Fail-closed readiness join; review-only, never execution."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from .guarded_decision_assembly import assemble_guarded_decision
@dataclass(frozen=True)
class ReadinessBundle:
 status:str; blockers:tuple[str,...]; assessment_id:str|None; output:str="NO_ORDER"; operator_review_required:bool=True; trading_authorized:bool=False

def assemble_readiness_bundle(*,assessment,sizing,portfolio_risk,account_limits):
 missing=[f"{name.upper()}_MISSING" for name,value in (("assessment",assessment),("sizing",sizing),("portfolio_risk",portfolio_risk),("account_limits",account_limits)) if value is None]
 aid=assessment.get("assessment_id") if isinstance(assessment,dict) else None
 if missing:return ReadinessBundle("BLOCKED",tuple(sorted(missing)),aid)
 try:assembled=assemble_guarded_decision(assessment=assessment,sizing=sizing,portfolio_risk=portfolio_risk,account_limits=account_limits)
 except Exception:return ReadinessBundle("BLOCKED",("ASSEMBLY_ERROR",),aid)
 status=assembled.status if assembled.status=="READY_FOR_OPERATOR_OR_PAPER_REVIEW" else "BLOCKED"
 blockers=tuple(sorted(set(assembled.reasons)))
 return ReadinessBundle(status,blockers,assembled.assessment_id)
