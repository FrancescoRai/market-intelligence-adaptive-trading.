"""Review-only projected margin assessment from explicit broker-provided estimates."""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from typing import Any
from datetime import datetime

@dataclass(frozen=True)
class ProjectedMarginPolicy:
    minimum_free_margin_after: Decimal=Decimal("0")
    minimum_margin_level_percent_after: Decimal|None=None

@dataclass(frozen=True)
class BrokerMarginEstimate:
    amount: Decimal
    currency: str
    instrument: str
    side: str
    quantity: Decimal
    account_scope: str
    broker: str
    server: str
    observed_at: str
    received_at: str
    source: str
    snapshot_id: str
    calculation_basis: str
    quality_status: str
    freshness_status: str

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
    evidence_snapshot_id:str|None=None
    evidence_source:str|None=None

def _d(v):
 if v is None or isinstance(v,bool):return None
 try:x=Decimal(str(v))
 except (InvalidOperation,ValueError,TypeError):return None
 return x if x.is_finite() else None

def assess_projected_margin(account,candidate_requirement:Any,policy:ProjectedMarginPolicy|None,*,calculation_basis:str,
                            candidate_sizing:Any=None,proposal:Any=None,as_of:str|None=None,
                            evidence_max_age_seconds:int|None=None):
 if policy is None:return None
 reasons=[]
 env=getattr(account,"envelope",None)
 if env is None or env.quality_status!="VALID" or env.freshness_status!="FRESH":reasons.append("ACCOUNT_SNAPSHOT_NOT_VALID_AND_FRESH")
 evidence=candidate_requirement if isinstance(candidate_requirement,BrokerMarginEstimate) else None
 req=_d(evidence.amount if evidence is not None else candidate_requirement)
 current=_d(getattr(account,"margin_used",None));free=_d(getattr(account,"margin_free",None));equity=_d(getattr(account,"equity",None))
 minfree=_d(policy.minimum_free_margin_after);minlevel=_d(policy.minimum_margin_level_percent_after)
 if current is None or current<0:reasons.append("CURRENT_MARGIN_INVALID")
 if free is None or free<0:reasons.append("FREE_MARGIN_INVALID")
 if equity is None or equity<=0:reasons.append("EQUITY_INVALID")
 if req is None or req<0:reasons.append("CANDIDATE_MARGIN_REQUIREMENT_INVALID")
 if minfree is None or minfree<0:reasons.append("MINIMUM_FREE_MARGIN_POLICY_INVALID")
 if minlevel is not None and minlevel<0:reasons.append("MINIMUM_MARGIN_LEVEL_POLICY_INVALID")
 if not isinstance(calculation_basis,str) or not calculation_basis.strip():reasons.append("MARGIN_CALCULATION_BASIS_REQUIRED")
 if evidence is not None:
  if evidence.calculation_basis!=calculation_basis:reasons.append("MARGIN_ESTIMATE_BASIS_MISMATCH")
  account_env=getattr(account,"envelope",None)
  if evidence.quality_status!="VALID" or evidence.freshness_status!="FRESH":reasons.append("MARGIN_ESTIMATE_NOT_VALID_AND_FRESH")
  if account_env is None or (evidence.account_scope,evidence.broker,evidence.server)!=(account_env.account_scope,account_env.broker,account_env.server):reasons.append("MARGIN_ESTIMATE_ACCOUNT_IDENTITY_MISMATCH")
  if evidence.currency!=getattr(account,"account_currency",None):reasons.append("MARGIN_ESTIMATE_CURRENCY_MISMATCH")
  if proposal is None or evidence.instrument!=getattr(proposal,"symbol",None) or evidence.side!={"LONG":"BUY","SHORT":"SELL"}.get(getattr(proposal,"side",None)):reasons.append("MARGIN_ESTIMATE_CANDIDATE_MISMATCH")
  sized_quantity=_d(getattr(candidate_sizing,"candidate_volume",None))
  if sized_quantity is None or evidence.quantity!=sized_quantity:reasons.append("MARGIN_ESTIMATE_QUANTITY_MISMATCH")
  try:
   cutoff=datetime.fromisoformat(str(as_of).replace("Z","+00:00"));observed=datetime.fromisoformat(evidence.observed_at.replace("Z","+00:00"));received=datetime.fromisoformat(evidence.received_at.replace("Z","+00:00"))
   if any(x.tzinfo is None or x.utcoffset() is None for x in (cutoff,observed,received)) or observed>received or received>cutoff:raise ValueError
   if isinstance(evidence_max_age_seconds,bool) or not isinstance(evidence_max_age_seconds,int) or evidence_max_age_seconds<=0 or (cutoff-observed).total_seconds()>evidence_max_age_seconds:reasons.append("MARGIN_ESTIMATE_STALE")
  except (TypeError,ValueError):reasons.append("MARGIN_ESTIMATE_TIMESTAMP_INVALID")
  if not all(isinstance(value,str) and value.strip() for value in (evidence.source,evidence.snapshot_id,evidence.calculation_basis)):reasons.append("MARGIN_ESTIMATE_PROVENANCE_MISSING")
 if reasons:return ProjectedMarginResult("INSUFFICIENT_DATA",tuple(sorted(set(reasons))),current,req,None,free,None,None,calculation_basis if isinstance(calculation_basis,str) else "",evidence_snapshot_id=evidence.snapshot_id if evidence else None,evidence_source=evidence.source if evidence else None)
 projected=current+req
 projected_free=free-req
 level=(equity/projected*Decimal("100")) if projected>0 else None
 breach=[]
 if projected_free<minfree:breach.append("PROJECTED_FREE_MARGIN_BELOW_POLICY")
 if minlevel is not None and (level is None or level<minlevel):breach.append("PROJECTED_MARGIN_LEVEL_BELOW_POLICY")
 return ProjectedMarginResult("BLOCKED" if breach else "PASS_FOR_RISK_REVIEW",tuple(breach),current,req,projected,free,projected_free,level,calculation_basis,evidence_snapshot_id=evidence.snapshot_id if evidence else None,evidence_source=evidence.source if evidence else None)
