"""Tests for durable risk baseline bookkeeping; do not imply broker validation."""
from datetime import datetime, timezone
from decimal import Decimal
import pytest

from market_intelligence.risk_baseline_store import RiskBaselineStore


def ts(day=25, hour=12):
    return datetime(2026, 11, day, hour, tzinfo=timezone.utc)


def test_initialize_is_idempotent(tmp_path):
    store = RiskBaselineStore(tmp_path / "risk.sqlite")
    first = store.initialize_session(account_scope="acct", session_date_utc="2026-11-25", equity="1000", observed_at=ts())
    second = store.initialize_session(account_scope="acct", session_date_utc="2026-11-25", equity="900", observed_at=ts())
    assert first.session_start_equity == second.session_start_equity == Decimal("1000")
    assert second.peak_equity == Decimal("1000")


def test_peak_only_moves_upward(tmp_path):
    store = RiskBaselineStore(tmp_path / "risk.sqlite")
    store.initialize_session(account_scope="acct", session_date_utc="2026-11-25", equity="1000", observed_at=ts())
    assert store.observe_equity(account_scope="acct", session_date_utc="2026-11-25", equity="1100", observed_at=ts()).peak_equity == Decimal("1100")
    assert store.observe_equity(account_scope="acct", session_date_utc="2026-11-25", equity="950", observed_at=ts()).peak_equity == Decimal("1100")


def test_scope_and_session_isolation(tmp_path):
    store = RiskBaselineStore(tmp_path / "risk.sqlite")
    store.initialize_session(account_scope="a", session_date_utc="2026-11-25", equity="100", observed_at=ts())
    assert store.get(account_scope="b", session_date_utc="2026-11-25") is None
    assert store.get(account_scope="a", session_date_utc="2026-11-26") is None


def test_observe_requires_existing_baseline(tmp_path):
    store = RiskBaselineStore(tmp_path / "risk.sqlite")
    with pytest.raises(LookupError):
        store.observe_equity(account_scope="acct", session_date_utc="2026-11-25", equity="100", observed_at=ts())


@pytest.mark.parametrize("equity", ["0", "-1", "NaN", "Infinity", True])
def test_invalid_equity_rejected(tmp_path, equity):
    store = RiskBaselineStore(tmp_path / "risk.sqlite")
    with pytest.raises(ValueError):
        store.initialize_session(account_scope="acct", session_date_utc="2026-11-25", equity=equity, observed_at=ts())
