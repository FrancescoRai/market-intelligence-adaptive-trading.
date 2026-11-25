"""Durable risk baselines for daily loss and peak drawdown guards.

SQLite-backed baseline bookkeeping only. This module does not connect to a broker,
calculate trade size, authorize trading, or submit orders. UTC session identity
and account scope are explicit; writes are transactional.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import sqlite3
from pathlib import Path


def _decimal(value) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("equity must be finite Decimal-compatible numeric")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("equity must be finite Decimal-compatible numeric") from exc
    if not result.is_finite() or result <= 0:
        raise ValueError("equity must be positive and finite")
    return result


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamps must be timezone-aware")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class RiskBaseline:
    account_scope: str
    session_date_utc: str
    session_start_equity: Decimal
    peak_equity: Decimal
    updated_at: str
    version: int


class RiskBaselineStore:
    """Explicit SQLite store; caller supplies session date and observed equity."""

    def __init__(self, database_path: str | Path):
        self.path = Path(database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS risk_baselines (
                    account_scope TEXT NOT NULL,
                    session_date_utc TEXT NOT NULL,
                    session_start_equity TEXT NOT NULL,
                    peak_equity TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    PRIMARY KEY (account_scope, session_date_utc)
                )
            """)

    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=10.0)
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    def initialize_session(self, *, account_scope: str, session_date_utc: str,
                           equity, observed_at: datetime) -> RiskBaseline:
        if not account_scope or not account_scope.strip():
            raise ValueError("account_scope is required")
        date = datetime.strptime(session_date_utc, "%Y-%m-%d").date().isoformat()
        stamp = _utc(observed_at).isoformat()
        value = _decimal(equity)
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT session_start_equity, peak_equity, updated_at, version "
                "FROM risk_baselines WHERE account_scope=? AND session_date_utc=?",
                (account_scope, date),
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT INTO risk_baselines VALUES (?, ?, ?, ?, ?, 1)",
                    (account_scope, date, str(value), str(value), stamp),
                )
                row = (str(value), str(value), stamp, 1)
            connection.commit()
        return RiskBaseline(account_scope, date, Decimal(row[0]), Decimal(row[1]), row[2], row[3])

    def observe_equity(self, *, account_scope: str, session_date_utc: str,
                       equity, observed_at: datetime) -> RiskBaseline:
        value = _decimal(equity)
        stamp = _utc(observed_at).isoformat()
        date = datetime.strptime(session_date_utc, "%Y-%m-%d").date().isoformat()
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT session_start_equity, peak_equity, updated_at, version "
                "FROM risk_baselines WHERE account_scope=? AND session_date_utc=?",
                (account_scope, date),
            ).fetchone()
            if row is None:
                connection.rollback()
                raise LookupError("baseline missing; initialize session explicitly")
            peak = max(Decimal(row[1]), value)
            connection.execute(
                "UPDATE risk_baselines SET peak_equity=?, updated_at=?, version=version+1 "
                "WHERE account_scope=? AND session_date_utc=?",
                (str(peak), stamp, account_scope, date),
            )
            connection.commit()
            version = row[3] + 1
        return RiskBaseline(account_scope, date, Decimal(row[0]), peak, stamp, version)

    def get(self, *, account_scope: str, session_date_utc: str) -> RiskBaseline | None:
        date = datetime.strptime(session_date_utc, "%Y-%m-%d").date().isoformat()
        with self._connect() as connection:
            row = connection.execute(
                "SELECT session_start_equity, peak_equity, updated_at, version "
                "FROM risk_baselines WHERE account_scope=? AND session_date_utc=?",
                (account_scope, date),
            ).fetchone()
        if row is None:
            return None
        return RiskBaseline(account_scope, date, Decimal(row[0]), Decimal(row[1]), row[2], row[3])
