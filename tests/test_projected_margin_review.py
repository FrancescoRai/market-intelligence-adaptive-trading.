from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.projected_margin_review import ProjectedMarginPolicy,assess_projected_margin

def account():
 return SimpleNamespace(envelope=SimpleNamespace(quality_status="VALID",freshness_status="FRESH"),margin_used=Decimal("100"),margin_free=Decimal("900"),equity=Decimal("1000"))
def test_projection_passes():
 r=assess_projected_margin(account(),Decimal("200"),ProjectedMarginPolicy(Decimal("500"),Decimal("200")),calculation_basis="broker-provided")
 assert r.status=="PASS_FOR_RISK_REVIEW" and r.projected_free_margin==Decimal("700")
def test_free_margin_policy_breach():
 r=assess_projected_margin(account(),Decimal("500"),ProjectedMarginPolicy(Decimal("500")),calculation_basis="broker-provided")
 assert r.status=="BLOCKED" and "PROJECTED_FREE_MARGIN_BELOW_POLICY" in r.reason_codes
def test_missing_candidate_requirement_fail_closed():
 r=assess_projected_margin(account(),None,ProjectedMarginPolicy(),calculation_basis="unknown")
 assert r.status=="INSUFFICIENT_DATA"
def test_stale_account_fail_closed():
 a=account();a.envelope.freshness_status="STALE"
 r=assess_projected_margin(a,Decimal("100"),ProjectedMarginPolicy(),calculation_basis="provided")
 assert r.status=="INSUFFICIENT_DATA"
def test_zero_projected_margin_level_is_none():
 a=account();a.margin_used=Decimal("0")
 r=assess_projected_margin(a,Decimal("0"),ProjectedMarginPolicy(),calculation_basis="broker")
 assert r.projected_margin_level_percent is None
