"""Deterministic review circuit-breaker evaluation; state transitions are explicit and non-executing."""
from dataclasses import dataclass
from typing import Sequence

@dataclass(frozen=True)
class CircuitBreakerPolicy:
    critical_reason_codes: tuple[str,...]=("DATA_INTEGRITY_FAILURE","ACCOUNT_ANOMALY","RISK_LIMIT_BREACH","SOURCE_UNAVAILABLE")
    require_manual_reset: bool=True

@dataclass(frozen=True)
class CircuitBreakerAssessment:
    state: str
    triggered: bool
    reasons: tuple[str,...]
    reset_required: bool
    execution_authorized: bool=False

def assess_circuit_breaker(*,events: Sequence[str],policy:CircuitBreakerPolicy,previous_state:str="CLOSED",manual_reset:bool=False)->CircuitBreakerAssessment:
    if previous_state not in {"CLOSED","OPEN"}: return CircuitBreakerAssessment("OPEN",True,("PREVIOUS_STATE_INVALID",),True)
    triggered=any(e in policy.critical_reason_codes for e in events)
    reasons=tuple(sorted(set(e for e in events if e in policy.critical_reason_codes)))
    if previous_state=="OPEN":
        if manual_reset and policy.require_manual_reset and not triggered:
            return CircuitBreakerAssessment("CLOSED",False,(),False)
        return CircuitBreakerAssessment("OPEN",True,reasons or ("RESET_NOT_AUTHORIZED",),True)
    if triggered:return CircuitBreakerAssessment("OPEN",True,reasons,True)
    return CircuitBreakerAssessment("CLOSED",False,(),False)
