"""Review-only projected margin assessment from explicit broker-provided estimates."""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from typing import Any

@dataclass(frozen=True)
class ProjectedMarginPolicy:
    minimum_free_margin_after: Decimal=Decimal("0")
    minimum_margin_level_percent_after: Decimal|None=None

@dataclass(frozen=True)
class ProjectedMarginResult:
    status:str
    reason_codes:tuple[str,...]
    current_margin:Decimal|None
    candidate_margin_requirement:Decimal|None
    projected_margin_used:Decimal|None
    free_margin_before:Decimal|None
    projected_free_margin:Decimal|None
    projected_margin_level_percent:Decimal|None
    calculation_basis:str
    execution_authorized:bool=False

def _d(v):
 if v is None or isinstance(v,bool):return None
 try:x=Decimal(str(v))
 except (InvalidOperation,ValueError,TypeError):return None
 return x if x.is_finite() else None

def assess_projected_margin(account,candidate_requirement:Any,policy:ProjectedMarginPolicy|None,*,calculation_basis:str):
 if policy is None:return None
 reasons=[]
 env=getattr(account,"envelope",None)
 if env is None or env.quality_status!="VALID" or env.freshness_status!="FRESH":reasons.append("ACCOUNT_SNAPSHOT_NOT_VALID_AND_FRESH")
 current=_d(getattr(account,"margin_used",None));free=_d(getattr(account,"margin_free",None));equity=_d(getattr(account,"equity",None));req=_d(candidate_requirement)
 minfree=_d(policy.minimum_free_margin_after);minlevel=_d(policy.minimum_margin_level_percent_after)
 if current is None or current<0:reasons.append("CURRENT_MARGIN_INVALID")
 if free is None or free<0:reasons.append("FREE_MARGIN_INVALID")
 if equity is None or equity<=0:reasons.append("EQUITY_INVALID")
 if req is None or req<0:reasons.append("CANDIDATE_MARGIN_REQUIREMENT_INVALID")
 if minfree is None or minfree<0:reasons.append("MINIMUM_FREE_MARGIN_POLICY_INVALID")
 if minlevel is not None and minlevel<0:reasons.append("MINIMUM_MARGIN_LEVEL_POLICY_INVALID")
 if not isinstance(calculation_basis,str) or not calculation_basis.strip():reasons.append("MARGIN_CALCULATION_BASIS_REQUIRED")
 if reasons:return ProjectedMarginResult("INSUFFICIENT_DATA",tuple(sorted(set(reasons))),current,req,None,free,None,None,calculation_basis if isinstance(calculation_basis,str) else "")
 projected=current+req
 projected_free=free-req
 level=(equity/projected*Decimal("100")) if projected>0 else None
 breach=[]
 if projected_free<minfree:breach.append("PROJECTED_FREE_MARGIN_BELOW_POLICY")
 if minlevel is not None and (level is None or level<minlevel):breach.append("PROJECTED_MARGIN_LEVEL_BELOW_POLICY")
 return ProjectedMarginResult("BLOCKED" if breach else "PASS_FOR_RISK_REVIEW",tuple(breach),current,req,projected,free,projected_free,level,calculation_basis)
