from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.account_state_risk_guard import AccountStateRiskPolicy, assess_account_state

def account(equity="10000",used="2000",free="8000",level="500"):
    return SimpleNamespace(envelope=SimpleNamespace(quality_status="VALID",freshness_status="FRESH"),equity=Decimal(equity),margin_used=Decimal(used),margin_free=Decimal(free),margin_level_percent=Decimal(level))

def policy():
    return AccountStateRiskPolicy(Decimal("0.5"),Decimal("1000"),Decimal("200"))

def test_account_state_passes_within_limits():
    r=assess_account_state(account(),policy())
    assert r.status=="PASS_ACCOUNT_STATE_REVIEW"
    assert r.execution_authorized is False

def test_account_state_blocks_high_margin_usage():
    r=assess_account_state(account(used="6000"),policy())
    assert "ACCOUNT_MARGIN_USAGE_LIMIT_EXCEEDED" in r.reason_codes

def test_account_state_blocks_low_free_margin_and_margin_level():
    r=assess_account_state(account(free="500",level="100"),policy())
    assert "ACCOUNT_FREE_MARGIN_BELOW_FLOOR" in r.reason_codes
    assert "ACCOUNT_MARGIN_LEVEL_BELOW_FLOOR" in r.reason_codes

def test_account_state_fail_closed_for_stale_or_missing_values():
    a=account(free="NaN")
    a.envelope.freshness_status="STALE"
    r=assess_account_state(a,policy())
    assert "ACCOUNT_SNAPSHOT_NOT_FRESH" in r.reason_codes
    assert "ACCOUNT_FREE_MARGIN_INVALID" in r.reason_codes
