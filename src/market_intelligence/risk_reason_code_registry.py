"""Deterministic registry for risk-review reason codes (diagnostic, review-only)."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ReasonCodeDefinition:
    code: str
    severity: str
    category: str
    description: str

_DEFINITIONS = [
("LEDGER_MISSING","CRITICAL","persistence","Circuit-breaker ledger absent; persisted state cannot be trusted."),
("LEDGER_CORRUPT","CRITICAL","persistence","Circuit-breaker ledger failed integrity or structural validation."),
("BREAKER_STORE_FAIL_SAFE","CRITICAL","persistence","Circuit-breaker store fail-safe state surfaced."),
("DAILY_BASELINE_REQUIRED","HIGH","daily_loss","Configured daily-loss review lacks a baseline."),
("HIGH_WATER_SNAPSHOT_REQUIRED","HIGH","drawdown","Configured drawdown review lacks a high-water snapshot."),
("ACCOUNT_CURRENCY_REQUIRED","HIGH","aggregate_risk","Account currency is required for monetary aggregation."),
("EXPOSURE_COVERAGE_INCOMPLETE","HIGH","aggregate_risk","Position coverage is incomplete."),
("AGGREGATE_STOP_RISK_LIMIT_EXCEEDED","CRITICAL","aggregate_risk","Combined stop-defined risk exceeds configured limit."),
("PROJECTED_FREE_MARGIN_BELOW_POLICY","CRITICAL","margin","Projected free margin breaches configured policy."),
("PROJECTED_MARGIN_LEVEL_BELOW_POLICY","CRITICAL","margin","Projected margin level breaches configured policy."),
("RISK_PROFILE_REQUIRED_CONTROL_MISSING","CRITICAL","configuration","A required risk control is missing from the validated configuration profile."),
("RISK_PROFILE_ACCOUNT_SCOPE_MISMATCH","CRITICAL","configuration","Risk profile scope does not match the reviewed account scope."),
("RISK_PROFILE_APPROVAL_REFERENCE_MISMATCH","CRITICAL","configuration","Profile approval reference does not match the supplied approval."),
("FX_CONVERSION_UNAVAILABLE_OR_STALE","CRITICAL","currency","Currency exposure conversion lacks a valid, fresh FX snapshot."),
("BROKER_METADATA_STALE_OR_FUTURE","CRITICAL","broker_metadata","Broker metadata snapshot is stale or timestamped after decision time."),
("BROKER_METADATA_IDENTITY_INCOMPLETE","HIGH","broker_metadata","Broker metadata identity is incomplete."),
("FX_EXPOSURE_AND_SNAPSHOT_PAIR_REQUIRED","CRITICAL","currency","Currency exposure and FX snapshots must be supplied together."),
("FX_CONVERSION_REVIEW_EXCEPTION","CRITICAL","currency","FX conversion review raised an exception and failed closed."),
("BROKER_METADATA_REVIEW_EXCEPTION","CRITICAL","broker_metadata","Broker metadata review raised an exception and failed closed."),
]
REGISTRY={c:ReasonCodeDefinition(c,s,cat,d) for c,s,cat,d in _DEFINITIONS}

def resolve_reason_code(code: str) -> ReasonCodeDefinition:
    if code in REGISTRY:return REGISTRY[code]
    return ReasonCodeDefinition(code,"WARNING","unregistered","Reason code has no registry entry; retain as unclassified diagnostic.")

def normalize_reason_codes(codes):
    """Stable deduplication and severity/code ordering."""
    rank={"CRITICAL":0,"HIGH":1,"WARNING":2,"INFO":3}
    defs={str(c):resolve_reason_code(str(c)) for c in codes if c is not None}
    return [ {"code":d.code,"severity":d.severity,"category":d.category,"description":d.description}
        for d in sorted(defs.values(),key=lambda d:(rank.get(d.severity,9),d.code)) ]
