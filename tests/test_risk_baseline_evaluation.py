from decimal import Decimal
from datetime import datetime, timezone
from market_intelligence.risk_baseline_store import RiskBaseline
from market_intelligence.risk_baseline_evaluation import evaluate_with_persisted_baseline


def baseline(scope="acct", date="2026-11-25"):
    return RiskBaseline(scope, date, Decimal("1000"), Decimal("1200"),
                       datetime(2026,11,25,tzinfo=timezone.utc).isoformat(), 3)


def test_missing_baseline_fails_closed():
    r=evaluate_with_persisted_baseline(baseline=None,account_scope="acct",session_date_utc="2026-11-25",current_equity="1000",max_daily_loss_fraction="0.05",max_drawdown_fraction="0.2")
    assert r.status=="INSUFFICIENT_DATA" and r.result is None


def test_mismatched_scope_fails_closed():
    r=evaluate_with_persisted_baseline(baseline=baseline("other"),account_scope="acct",session_date_utc="2026-11-25",current_equity="1000",max_daily_loss_fraction="0.05",max_drawdown_fraction="0.2")
    assert r.reason=="RISK_BASELINE_SCOPE_OR_DATE_MISMATCH"


def test_limit_result_passes_through():
    r=evaluate_with_persisted_baseline(baseline=baseline(),account_scope="acct",session_date_utc="2026-11-25",current_equity="1150",max_daily_loss_fraction="0.05",max_drawdown_fraction="0.2")
    assert r.status=="WITHIN_LIMIT"
    assert r.result is not None
