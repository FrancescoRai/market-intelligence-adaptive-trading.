"""Explicit fail-closed configuration profile for candidate-risk review."""
from dataclasses import dataclass
from typing import Mapping

@dataclass(frozen=True)
class RiskConfigurationProfile:
    profile_id: str
    version: str
    required_controls: tuple[str,...]
    optional_controls: tuple[str,...]=()
    maximum_missing_controls: int=0
    approval_reference: str=""
    account_scope: str=""

@dataclass(frozen=True)
class RiskProfileValidation:
    status: str
    reason_codes: tuple[str,...]
    configured_controls: tuple[str,...]
    missing_required_controls: tuple[str,...]
    missing_optional_controls: tuple[str,...]
    execution_authorized: bool=False

KNOWN={"sizing","portfolio_exposure","account_state","daily_loss","drawdown","transaction_cost","correlation","aggregate_stop_risk","projected_margin","circuit_breaker","risk_reference_store","currency_exposure","broker_metadata"}

def validate_risk_profile(profile: RiskConfigurationProfile, configured_controls: Mapping[str,bool], *, account_scope: str, approval_reference: str) -> RiskProfileValidation:
    reasons=[]
    if not isinstance(profile.profile_id,str) or not profile.profile_id.strip():reasons.append("RISK_PROFILE_ID_REQUIRED")
    if not isinstance(profile.version,str) or not profile.version.strip():reasons.append("RISK_PROFILE_VERSION_REQUIRED")
    if not isinstance(profile.approval_reference,str) or not profile.approval_reference.strip():reasons.append("RISK_PROFILE_APPROVAL_REFERENCE_REQUIRED")
    if profile.approval_reference!=approval_reference:reasons.append("RISK_PROFILE_APPROVAL_REFERENCE_MISMATCH")
    if profile.account_scope!=account_scope:reasons.append("RISK_PROFILE_ACCOUNT_SCOPE_MISMATCH")
    req=set(profile.required_controls);opt=set(profile.optional_controls)
    if req & opt:reasons.append("RISK_PROFILE_CONTROL_OVERLAP")
    if (req|opt)-KNOWN:reasons.append("RISK_PROFILE_UNKNOWN_CONTROL")
    if not isinstance(profile.maximum_missing_controls,int) or isinstance(profile.maximum_missing_controls,bool) or profile.maximum_missing_controls<0:reasons.append("RISK_PROFILE_MISSING_CONTROL_POLICY_INVALID")
    configured=tuple(sorted(k for k,v in configured_controls.items() if k in KNOWN and v is True))
    missing_req=tuple(sorted(k for k in req if configured_controls.get(k) is not True))
    missing_opt=tuple(sorted(k for k in opt if configured_controls.get(k) is not True))
    if missing_req:reasons.append("RISK_PROFILE_REQUIRED_CONTROL_MISSING")
    if len(missing_opt)>profile.maximum_missing_controls:reasons.append("RISK_PROFILE_OPTIONAL_CONTROL_THRESHOLD_EXCEEDED")
    status="PASS_PROFILE_REVIEW" if not reasons else "BLOCKED"
    return RiskProfileValidation(status,tuple(sorted(set(reasons))),configured,missing_req,missing_opt)
