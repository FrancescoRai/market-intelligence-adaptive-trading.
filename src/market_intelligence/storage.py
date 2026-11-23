"""SQLite metadata store. Market bars remain in versioned Parquet files."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS instruments (
    id INTEGER PRIMARY KEY,
    broker TEXT NOT NULL,
    server TEXT,
    symbol TEXT NOT NULL,
    description TEXT,
    currency_base TEXT,
    currency_profit TEXT,
    currency_margin TEXT,
    contract_size REAL,
    tick_size REAL,
    tick_value REAL,
    volume_min REAL,
    volume_max REAL,
    volume_step REAL,
    digits INTEGER,
    trade_mode INTEGER,
    observed_at TEXT NOT NULL,
    UNIQUE(broker, server, symbol)
);
CREATE TABLE IF NOT EXISTS data_sync_runs (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    requested_bars INTEGER NOT NULL,
    received_bars INTEGER NOT NULL,
    first_timestamp TEXT,
    last_timestamp TEXT,
    output_path TEXT,
    status TEXT NOT NULL,
    error TEXT,
    started_at TEXT NOT NULL,
    completed_at TEXT
);
CREATE TABLE IF NOT EXISTS sync_cursors (
    source TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    last_closed_bar_time TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (source, symbol, timeframe)
);
CREATE INDEX IF NOT EXISTS idx_sync_symbol_time ON data_sync_runs(symbol, timeframe, started_at);
INSERT OR IGNORE INTO schema_migrations(version) VALUES (1);
INSERT OR IGNORE INTO schema_migrations(version) VALUES (2);
"""


class SQLiteStore:
    def __init__(self, path: Path):
        self.path = path

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.executescript(SCHEMA)

    def record_instrument(self, *, broker: str, server: str | None, symbol: str,
                          info: dict, observed_at: str) -> None:
        fields = (
            "description", "currency_base", "currency_profit", "currency_margin",
            "contract_size", "trade_tick_size", "trade_tick_value", "volume_min",
            "volume_max", "volume_step", "digits", "trade_mode",
        )
        values = [getattr(info, key, None) for key in fields]
        with sqlite3.connect(self.path) as db:
            db.execute(
                """INSERT INTO instruments (
                    broker, server, symbol, description, currency_base, currency_profit,
                    currency_margin, contract_size, tick_size, tick_value, volume_min,
                    volume_max, volume_step, digits, trade_mode, observed_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(broker, server, symbol) DO UPDATE SET
                    description=excluded.description, currency_base=excluded.currency_base,
                    currency_profit=excluded.currency_profit, currency_margin=excluded.currency_margin,
                    contract_size=excluded.contract_size, tick_size=excluded.tick_size,
                    volume_min=excluded.volume_min, volume_max=excluded.volume_max,
                    volume_step=excluded.volume_step, digits=excluded.digits,
                    trade_mode=excluded.trade_mode, observed_at=excluded.observed_at""",
                (broker, server, symbol, *values, observed_at),
            )

    def record_sync(self, values: tuple) -> None:
        with sqlite3.connect(self.path) as db:
            db.execute(
                """INSERT INTO data_sync_runs (
                    source, symbol, timeframe, requested_bars, received_bars,
                    first_timestamp, last_timestamp, output_path, status, error,
                    started_at, completed_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", values,
            )

    def get_sync_cursor(self, source: str, symbol: str, timeframe: str) -> str | None:
        with sqlite3.connect(self.path) as db:
            row = db.execute(
                """SELECT last_closed_bar_time FROM sync_cursors
                   WHERE source=? AND symbol=? AND timeframe=?""",
                (source, symbol, timeframe),
            ).fetchone()
        return row[0] if row else None

    def advance_sync_cursor(self, source: str, symbol: str, timeframe: str,
                            last_closed_bar_time: str, updated_at: str) -> None:
        with sqlite3.connect(self.path) as db:
            db.execute(
                """INSERT INTO sync_cursors
                   (source, symbol, timeframe, last_closed_bar_time, updated_at)
                   VALUES (?,?,?,?,?)
                   ON CONFLICT(source, symbol, timeframe) DO UPDATE SET
                   last_closed_bar_time=excluded.last_closed_bar_time,
                   updated_at=excluded.updated_at
                   WHERE excluded.last_closed_bar_time >= sync_cursors.last_closed_bar_time""",
                (source, symbol, timeframe, last_closed_bar_time, updated_at),
            )

    def counts(self) -> dict[str, int]:
        with sqlite3.connect(self.path) as db:
            return {
                "instruments": db.execute("SELECT COUNT(*) FROM instruments").fetchone()[0],
                "sync_runs": db.execute("SELECT COUNT(*) FROM data_sync_runs").fetchone()[0],
                "sync_cursors": db.execute("SELECT COUNT(*) FROM sync_cursors").fetchone()[0],
            }
