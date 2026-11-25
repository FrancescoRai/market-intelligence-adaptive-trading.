from decimal import Decimal
from market_intelligence.account_loss_limits import evaluate_account_loss_limits


def test_daily_loss_cap_blocks():
    r=evaluate_account_loss_limits(current_equity=Decimal("9700"),session_start_equity=Decimal("10000"),
        peak_equity=Decimal("10000"),max_daily_loss_fraction=Decimal("0.03"),
        max_drawdown_fraction=Decimal("0.10"),session_id="s1",baseline_session_id="s1")
    assert r.status=="BLOCKED"
    assert "DAILY_LOSS_LIMIT_REACHED" in r.reasons


def test_drawdown_cap_blocks():
    r=evaluate_account_loss_limits(current_equity=Decimal("8500"),session_start_equity=Decimal("10000"),
        peak_equity=Decimal("12000"),max_daily_loss_fraction=Decimal("0.05"),
        max_drawdown_fraction=Decimal("0.20"),session_id="s1",baseline_session_id="s1")
    assert r.status=="BLOCKED"
    assert "ACCOUNT_DRAWDOWN_LIMIT_REACHED" in r.reasons


def test_session_baseline_mismatch_fails_closed():
    r=evaluate_account_loss_limits(current_equity=Decimal("9900"),session_start_equity=Decimal("10000"),
        peak_equity=Decimal("11000"),max_daily_loss_fraction=Decimal("0.05"),
        max_drawdown_fraction=Decimal("0.20"),session_id="today",baseline_session_id="yesterday")
    assert r.status=="INSUFFICIENT_DATA"
    assert "SESSION_BASELINE_ID_MISMATCH" in r.reasons


def test_nonpositive_cap_rejected():
    r=evaluate_account_loss_limits(current_equity=Decimal("9900"),session_start_equity=Decimal("10000"),
        peak_equity=Decimal("11000"),max_daily_loss_fraction=Decimal("0"),
        max_drawdown_fraction=Decimal("0.20"),session_id="s1",baseline_session_id="s1")
    assert r.status=="INSUFFICIENT_DATA"
    assert "LOSS_LIMIT_FRACTION_INVALID" in r.reasons
