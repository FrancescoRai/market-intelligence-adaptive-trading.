from decimal import Decimal
from market_intelligence.daily_loss_guard import evaluate_daily_loss_guard, daily_loss_guard_to_dict


def test_daily_loss_guard_passes_below_threshold():
    r=evaluate_daily_loss_guard(account_scope="A",session_start_equity=Decimal("10000"),
        current_equity=Decimal("9800"),session_start_at="2026-11-25T00:00:00Z",
        as_of="2026-11-25T12:00:00Z",max_daily_loss_fraction=Decimal("0.03"))
    assert r.status=="WITHIN_LIMIT"
    assert r.loss_amount==Decimal("200")


def test_daily_loss_guard_breach():
    r=evaluate_daily_loss_guard(account_scope="A",session_start_equity=Decimal("10000"),
        current_equity=Decimal("9700"),session_start_at="2026-11-25T00:00:00Z",
        as_of="2026-11-25T12:00:00Z",max_daily_loss_fraction=Decimal("0.03"))
    assert r.status=="BREACHED"
    assert "DAILY_LOSS_LIMIT_REACHED" in r.reason_codes


def test_daily_loss_guard_requires_same_utc_day():
    r=evaluate_daily_loss_guard(account_scope="A",session_start_equity=Decimal("10000"),
        current_equity=Decimal("9800"),session_start_at="2026-11-24T23:00:00Z",
        as_of="2026-11-25T12:00:00Z",max_daily_loss_fraction=Decimal("0.03"))
    assert r.status=="INSUFFICIENT_DATA"
    assert "SESSION_DATE_MISMATCH" in r.reason_codes


def test_daily_loss_guard_serializes():
    r=evaluate_daily_loss_guard(account_scope="A",session_start_equity=Decimal("10000"),
        current_equity=Decimal("9700"),session_start_at="2026-11-25T00:00:00Z",
        as_of="2026-11-25T12:00:00Z",max_daily_loss_fraction=Decimal("0.03"))
    d=daily_loss_guard_to_dict(r)
    assert d["status"]=="BREACHED"
    assert d["loss_amount"]=="300"
