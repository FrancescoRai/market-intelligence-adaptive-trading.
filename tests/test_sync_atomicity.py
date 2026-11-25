"""Tests for atomic sync audit and cursor persistence."""
import sqlite3
from pathlib import Path

from market_intelligence.storage import SQLiteStore


def _store(tmp_path):
    store = SQLiteStore(tmp_path / "metadata.db")
    store.initialize()
    return store


def _record(status="SUCCESS"):
    return ("SRC", "EURUSD", "M15", 100, 100, "2026-11-25T10:00:00+00:00",
            "2026-11-25T11:00:00+00:00", "bars.parquet", status, None,
            "2026-11-25T11:01:00+00:00", "2026-11-25T11:02:00+00:00")


def test_atomic_record_and_cursor_advance(tmp_path):
    store = _store(tmp_path)
    store.record_sync_and_advance_cursor(
        _record(), source="SRC", symbol="EURUSD", timeframe="M15",
        last_closed_bar_time="2026-11-25T11:00:00+00:00",
        updated_at="2026-11-25T11:02:00+00:00", advance_cursor=True,
    )
    assert store.get_sync_cursor("SRC", "EURUSD", "M15") == "2026-11-25T11:00:00+00:00"
    assert store.counts()["sync_runs"] == 1


def test_partial_sync_records_audit_without_cursor_advance(tmp_path):
    store = _store(tmp_path)
    store.record_sync_and_advance_cursor(
        _record("PARTIAL_CURSOR_HELD"), source="SRC", symbol="EURUSD", timeframe="M15",
        last_closed_bar_time="2026-11-25T11:00:00+00:00",
        updated_at="2026-11-25T11:02:00+00:00", advance_cursor=False,
    )
    assert store.get_sync_cursor("SRC", "EURUSD", "M15") is None
    assert store.counts()["sync_runs"] == 1


def test_transaction_rolls_back_audit_if_cursor_write_fails(tmp_path):
    store = _store(tmp_path)
    # A trigger forces failure in the cursor insert/update inside the same transaction.
    with sqlite3.connect(store.path) as db:
        db.execute("""CREATE TRIGGER reject_cursor BEFORE INSERT ON sync_cursors
                    BEGIN SELECT RAISE(ABORT, 'forced cursor failure'); END""")
    try:
        store.record_sync_and_advance_cursor(
            _record(), source="SRC", symbol="EURUSD", timeframe="M15",
            last_closed_bar_time="2026-11-25T11:00:00+00:00",
            updated_at="2026-11-25T11:02:00+00:00", advance_cursor=True,
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("expected cursor write to fail")
    assert store.counts()["sync_runs"] == 0
    assert store.get_sync_cursor("SRC", "EURUSD", "M15") is None
