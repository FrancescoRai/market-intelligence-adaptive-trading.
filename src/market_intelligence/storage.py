"""SQLite metadata store with a forward-only, fingerprinted schema registry.

Market bars remain in versioned Parquet files. Existing public store methods are
kept stable; initialize() is the only schema-management entry point.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable


LATEST_SCHEMA_VERSION = 3


def _normalize_default(value: object) -> str | None:
    """Normalize SQL formatting without changing quoted literal contents."""
    if value is None:
        return None
    source = str(value).strip()
    normalized = []
    quote = None
    index = 0
    while index < len(source):
        char = source[index]
        if quote is not None:
            normalized.append(char)
            if char == quote:
                if index + 1 < len(source) and source[index + 1] == quote:
                    normalized.append(source[index + 1])
                    index += 1
                else:
                    quote = None
        elif char in ("'", '"', "`"):
            quote = char
            normalized.append(char)
        elif char == "[":
            quote = "]"
            normalized.append(char)
        elif not char.isspace():
            normalized.append(char)
        index += 1

    result = "".join(normalized)
    while result.startswith("(") and result.endswith(")"):
        depth = 0
        quote = None
        wraps_expression = True
        index = 0
        while index < len(result):
            char = result[index]
            if quote is not None:
                if char == quote:
                    if index + 1 < len(result) and result[index + 1] == quote:
                        index += 1
                    else:
                        quote = None
            elif char in ("'", '"', "`"):
                quote = char
            elif char == "[":
                quote = "]"
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0 and index != len(result) - 1:
                    wraps_expression = False
                    break
            index += 1
        if not wraps_expression or depth != 0:
            break
        result = result[1:-1]
    return result


def _table_columns(connection: sqlite3.Connection, table: str) -> tuple:
    rows = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
    return tuple(
        (
            row[1], str(row[2]).upper(), int(row[3]),
            _normalize_default(row[4]), int(row[5]),
        )
        for row in rows
    )


def _index_columns(connection: sqlite3.Connection, index: str) -> tuple:
    rows = connection.execute(f'PRAGMA index_xinfo("{index}")').fetchall()
    key_rows = sorted((row for row in rows if int(row[5]) == 1), key=lambda row: row[0])
    columns = tuple(row[2] for row in key_rows)
    ordering = tuple((int(row[3]), row[4]) for row in key_rows)
    return columns, ordering


def _table_indexes(connection: sqlite3.Connection, table: str) -> tuple:
    rows = connection.execute(f'PRAGMA index_list("{table}")').fetchall()
    return tuple(
        sorted(
            (
                row[1], int(row[2]), row[3], int(row[4]),
                *_index_columns(connection, row[1]),
            )
            for row in rows
        )
    )


def _table_foreign_keys(connection: sqlite3.Connection, table: str) -> tuple:
    return tuple(connection.execute(f'PRAGMA foreign_key_list("{table}")').fetchall())


def _canonical_sql_tokens(sql: str | None) -> tuple[str, ...]:
    """Tokenize stored DDL while ignoring formatting and SQL comments."""
    if sql is None:
        return ()
    tokens = []
    index = 0
    while index < len(sql):
        char = sql[index]
        if char.isspace():
            index += 1
            continue
        if sql.startswith("--", index):
            newline = sql.find("\n", index + 2)
            index = len(sql) if newline < 0 else newline + 1
            continue
        if sql.startswith("/*", index):
            end = sql.find("*/", index + 2)
            if end < 0:
                return ("<unterminated-comment>",)
            index = end + 2
            continue
        if char in ("'", '"', "`"):
            quote = char
            end = index + 1
            value = []
            while end < len(sql):
                current = sql[end]
                if current == quote:
                    if end + 1 < len(sql) and sql[end + 1] == quote:
                        value.extend((current, current))
                        end += 2
                        continue
                    end += 1
                    break
                value.append(current)
                end += 1
            else:
                return ("<unterminated-quote>",)
            content = "".join(value)
            tokens.append(("literal:" + content) if quote == "'" else ("identifier:" + content.casefold()))
            index = end
            continue
        if char == "[":
            end = sql.find("]", index + 1)
            if end < 0:
                return ("<unterminated-identifier>",)
            tokens.append("identifier:" + sql[index + 1:end].casefold())
            index = end + 1
            continue
        if char.isalnum() or char == "_":
            end = index + 1
            while end < len(sql) and (sql[end].isalnum() or sql[end] in ("_", "$")):
                end += 1
            tokens.append("word:" + sql[index:end].casefold())
            index = end
            continue
        tokens.append("symbol:" + char)
        index += 1
    return tuple(tokens)


def _expected_ddl() -> dict[str, str]:
    return {
        "schema_migrations": """CREATE TABLE schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
        )""",
        "instruments": """CREATE TABLE instruments (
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
        )""",
        "data_sync_runs": """CREATE TABLE data_sync_runs (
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
        )""",
        "sync_cursors": """CREATE TABLE sync_cursors (
            source TEXT NOT NULL,
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            last_closed_bar_time TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (source, symbol, timeframe)
        )""",
        "market_state_snapshots": """CREATE TABLE market_state_snapshots (
            snapshot_id TEXT PRIMARY KEY,
            instrument TEXT NOT NULL,
            as_of TEXT NOT NULL,
            schema_version TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""",
        "idx_sync_symbol_time": "CREATE INDEX idx_sync_symbol_time ON data_sync_runs(symbol, timeframe, started_at)",
        "idx_market_state_instrument_time": "CREATE INDEX idx_market_state_instrument_time ON market_state_snapshots(instrument, as_of)",
    }


def _ddl_matches(connection: sqlite3.Connection, object_name: str) -> bool:
    row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE name=? AND type IN ('table','index')",
        (object_name,),
    ).fetchone()
    expected = _expected_ddl().get(object_name)
    return (
        row is not None
        and expected is not None
        and _canonical_sql_tokens(row[0]) == _canonical_sql_tokens(expected)
    )


def _has_check_constraint(connection: sqlite3.Connection, table: str) -> bool:
    row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    if row is None or row[0] is None:
        return False
    sql = row[0]
    index = 0
    while index < len(sql):
        char = sql[index]
        if char in ("'", '"', "`"):
            quote = char
            index += 1
            while index < len(sql):
                if sql[index] == quote:
                    if index + 1 < len(sql) and sql[index + 1] == quote:
                        index += 2
                        continue
                    index += 1
                    break
                index += 1
            continue
        if char == "[":
            index += 1
            while index < len(sql) and sql[index] != "]":
                index += 1
            index += 1
            continue
        if sql.startswith("--", index):
            newline = sql.find("\n", index + 2)
            index = len(sql) if newline < 0 else newline + 1
            continue
        if sql.startswith("/*", index):
            end = sql.find("*/", index + 2)
            index = len(sql) if end < 0 else end + 2
            continue
        if char.isalpha() or char == "_":
            end = index + 1
            while end < len(sql) and (sql[end].isalnum() or sql[end] == "_"):
                end += 1
            if sql[index:end].upper() == "CHECK":
                lookahead = end
                while lookahead < len(sql) and sql[lookahead].isspace():
                    lookahead += 1
                if lookahead < len(sql) and sql[lookahead] == "(":
                    return True
            index = end
            continue
        index += 1
    return False


def _application_objects(connection: sqlite3.Connection) -> tuple:
    rows = connection.execute(
        """SELECT type, name, tbl_name FROM sqlite_master
           WHERE name NOT GLOB 'sqlite_*'
           ORDER BY type, name"""
    ).fetchall()
    return tuple((row[0], row[1], row[2]) for row in rows)


def _expected_columns() -> dict[str, tuple]:
    # Each tuple is (name, declared type, notnull, normalized default, pk ordinal).
    return {
        "schema_migrations": (
            ("version", "INTEGER", 0, None, 1),
            ("applied_at", "TEXT", 1, "strftime('%Y-%m-%dT%H:%M:%fZ','now')", 0),
        ),
        "instruments": (
            ("id", "INTEGER", 0, None, 1),
            ("broker", "TEXT", 1, None, 0),
            ("server", "TEXT", 0, None, 0),
            ("symbol", "TEXT", 1, None, 0),
            ("description", "TEXT", 0, None, 0),
            ("currency_base", "TEXT", 0, None, 0),
            ("currency_profit", "TEXT", 0, None, 0),
            ("currency_margin", "TEXT", 0, None, 0),
            ("contract_size", "REAL", 0, None, 0),
            ("tick_size", "REAL", 0, None, 0),
            ("tick_value", "REAL", 0, None, 0),
            ("volume_min", "REAL", 0, None, 0),
            ("volume_max", "REAL", 0, None, 0),
            ("volume_step", "REAL", 0, None, 0),
            ("digits", "INTEGER", 0, None, 0),
            ("trade_mode", "INTEGER", 0, None, 0),
            ("observed_at", "TEXT", 1, None, 0),
        ),
        "data_sync_runs": (
            ("id", "INTEGER", 0, None, 1),
            ("source", "TEXT", 1, None, 0),
            ("symbol", "TEXT", 1, None, 0),
            ("timeframe", "TEXT", 1, None, 0),
            ("requested_bars", "INTEGER", 1, None, 0),
            ("received_bars", "INTEGER", 1, None, 0),
            ("first_timestamp", "TEXT", 0, None, 0),
            ("last_timestamp", "TEXT", 0, None, 0),
            ("output_path", "TEXT", 0, None, 0),
            ("status", "TEXT", 1, None, 0),
            ("error", "TEXT", 0, None, 0),
            ("started_at", "TEXT", 1, None, 0),
            ("completed_at", "TEXT", 0, None, 0),
        ),
        "sync_cursors": (
            ("source", "TEXT", 1, None, 1),
            ("symbol", "TEXT", 1, None, 2),
            ("timeframe", "TEXT", 1, None, 3),
            ("last_closed_bar_time", "TEXT", 1, None, 0),
            ("updated_at", "TEXT", 1, None, 0),
        ),
        "market_state_snapshots": (
            ("snapshot_id", "TEXT", 0, None, 1),
            ("instrument", "TEXT", 1, None, 0),
            ("as_of", "TEXT", 1, None, 0),
            ("schema_version", "TEXT", 1, None, 0),
            ("payload_json", "TEXT", 1, None, 0),
            ("created_at", "TEXT", 1, None, 0),
        ),
    }


def _expected_indexes() -> dict[str, tuple]:
    # Index tuples: (name, unique, origin, partial, ordered columns).
    return {
        "schema_migrations": (),
        "instruments": (
            ("sqlite_autoindex_instruments_1", 1, "u", 0, ("broker", "server", "symbol"), ((0, "BINARY"), (0, "BINARY"), (0, "BINARY"))),
        ),
        "data_sync_runs": (
            ("idx_sync_symbol_time", 0, "c", 0, ("symbol", "timeframe", "started_at"), ((0, "BINARY"), (0, "BINARY"), (0, "BINARY"))),
        ),
        "sync_cursors": (
            ("sqlite_autoindex_sync_cursors_1", 1, "pk", 0, ("source", "symbol", "timeframe"), ((0, "BINARY"), (0, "BINARY"), (0, "BINARY"))),
        ),
        "market_state_snapshots": (
            ("idx_market_state_instrument_time", 0, "c", 0, ("instrument", "as_of"), ((0, "BINARY"), (0, "BINARY"))),
            ("sqlite_autoindex_market_state_snapshots_1", 1, "pk", 0, ("snapshot_id",), ((0, "BINARY"),)),
        ),
    }


def _fingerprint_matches(connection: sqlite3.Connection, version: int) -> bool:
    expected_columns = _expected_columns()
    expected_indexes = _expected_indexes()
    tables_by_version = {
        1: {"schema_migrations", "instruments", "data_sync_runs"},
        2: {"schema_migrations", "instruments", "data_sync_runs", "sync_cursors"},
        3: {"schema_migrations", "instruments", "data_sync_runs", "sync_cursors", "market_state_snapshots"},
    }
    expected_tables = tables_by_version[version]
    actual_tables = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT GLOB 'sqlite_*'"
        ).fetchall()
    }
    if actual_tables != expected_tables:
        return False

    table_properties = {
        row[1]: (row[2], int(row[3]), int(row[4]), int(row[5]))
        for row in connection.execute("PRAGMA table_list").fetchall()
        if row[0] == "main" and row[1] in expected_tables
    }
    if table_properties != {
        table: ("table", len(expected_columns[table]), 0, 0)
        for table in expected_tables
    }:
        return False

    expected_objects = {
        ("table", name, name) for name in expected_tables
    }
    expected_objects.update(
        ("index", index[0], table)
        for table in expected_tables
        for index in expected_indexes[table]
        if not index[0].startswith("sqlite_autoindex_")
    )
    if set(_application_objects(connection)) != expected_objects:
        return False

    for table in expected_tables:
        if not _ddl_matches(connection, table):
            return False
        if _table_columns(connection, table) != expected_columns[table]:
            return False
        if _table_indexes(connection, table) != expected_indexes[table]:
            return False
        if _table_foreign_keys(connection, table):
            return False
        for index in expected_indexes[table]:
            if not index[0].startswith("sqlite_autoindex_") and not _ddl_matches(connection, index[0]):
                return False
        if _has_check_constraint(connection, table):
            return False
    return True


def _read_versions(connection: sqlite3.Connection) -> tuple[int, ...]:
    rows = connection.execute(
        "SELECT version FROM schema_migrations ORDER BY version"
    ).fetchall()
    versions = []
    for row in rows:
        value = row[0]
        if isinstance(value, bool) or not isinstance(value, int):
            raise RuntimeError("schema_migrations contains a non-integer version")
        versions.append(value)
    return tuple(versions)


def _classify_schema(connection: sqlite3.Connection) -> str:
    objects = _application_objects(connection)
    if not objects:
        return "EMPTY"

    tables = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT GLOB 'sqlite_*'"
        ).fetchall()
    }
    if "schema_migrations" not in tables:
        raise RuntimeError("Unrecognized SQLite database: schema_migrations is missing")

    if not _fingerprint_matches(connection, 1) and not _fingerprint_matches(connection, 2) and not _fingerprint_matches(connection, 3):
        raise RuntimeError("Ambiguous SQLite schema fingerprint; refusing automatic migration")

    versions = _read_versions(connection)
    if versions and versions[-1] > LATEST_SCHEMA_VERSION:
        raise RuntimeError("Database schema version is newer than this application")
    if versions == (1,) and _fingerprint_matches(connection, 1):
        return "LEGACY_S1"
    if versions == (1, 2) and _fingerprint_matches(connection, 2):
        return "LEGACY_S2"
    if versions == (1, 2) and _fingerprint_matches(connection, 3):
        return "LEGACY_S2_MS_UNVERSIONED"
    if versions == (1, 2, 3) and _fingerprint_matches(connection, 3):
        return "CURRENT"
    raise RuntimeError("SQLite schema markers and structural fingerprint disagree")


def _migration_v1(connection: sqlite3.Connection) -> None:
    connection.execute(
        """CREATE TABLE schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
        )"""
    )
    connection.execute(
        """CREATE TABLE instruments (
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
        )"""
    )
    connection.execute(
        """CREATE TABLE data_sync_runs (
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
        )"""
    )
    connection.execute(
        "CREATE INDEX idx_sync_symbol_time ON data_sync_runs(symbol, timeframe, started_at)"
    )
    connection.execute("INSERT INTO schema_migrations(version) VALUES (1)")


def _migration_v2(connection: sqlite3.Connection) -> None:
    connection.execute(
        """CREATE TABLE sync_cursors (
            source TEXT NOT NULL,
            symbol TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            last_closed_bar_time TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (source, symbol, timeframe)
        )"""
    )
    connection.execute("INSERT INTO schema_migrations(version) VALUES (2)")


def _migration_v3(connection: sqlite3.Connection) -> None:
    existing = {
        row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT GLOB 'sqlite_*'"
        ).fetchall()
    }
    if "market_state_snapshots" not in existing:
        connection.execute(
            """CREATE TABLE market_state_snapshots (
                snapshot_id TEXT PRIMARY KEY,
                instrument TEXT NOT NULL,
                as_of TEXT NOT NULL,
                schema_version TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        connection.execute(
            """CREATE INDEX idx_market_state_instrument_time
               ON market_state_snapshots(instrument, as_of)"""
        )
    # If the exact legacy table already exists, this is an adoption marker,
    # not a claim that the historical commit recorded migration 3.
    connection.execute("INSERT INTO schema_migrations(version) VALUES (3)")


_MIGRATIONS: tuple[tuple[int, Callable[[sqlite3.Connection], None]], ...] = (
    (1, _migration_v1),
    (2, _migration_v2),
    (3, _migration_v3),
)


class SQLiteStore:
    def __init__(self, path: Path):
        self.path = Path(path)

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN IMMEDIATE")
            state = _classify_schema(connection)
            if state == "CURRENT":
                connection.commit()
                return

            completed = 0 if state == "EMPTY" else (
                1 if state == "LEGACY_S1" else 2
            )
            for version, migration in _MIGRATIONS:
                if version <= completed:
                    continue
                migration(connection)
                if not _fingerprint_matches(connection, version):
                    raise RuntimeError(
                        f"SQLite migration {version} failed its structural postcondition"
                    )
                expected_versions = tuple(range(1, version + 1))
                if _read_versions(connection) != expected_versions:
                    raise RuntimeError(
                        f"SQLite migration {version} produced unexpected version markers"
                    )
            if not _fingerprint_matches(connection, LATEST_SCHEMA_VERSION):
                raise RuntimeError("SQLite schema does not match the latest registered fingerprint")
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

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

    def record_market_state(self, snapshot: dict) -> str:
        import hashlib
        import json
        payload = json.dumps(snapshot, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        snapshot_id = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        with sqlite3.connect(self.path) as db:
            db.execute(
                """INSERT OR IGNORE INTO market_state_snapshots
                   (snapshot_id, instrument, as_of, schema_version, payload_json, created_at)
                   VALUES (?,?,?,?,?,?)""",
                (snapshot_id, snapshot["instrument"], snapshot["as_of"],
                 snapshot["schema_version"], payload, snapshot.get("generated_at", snapshot["as_of"])),
            )
        return snapshot_id

    def latest_market_state(self, instrument: str) -> dict | None:
        import json
        with sqlite3.connect(self.path) as db:
            row = db.execute(
                """SELECT payload_json FROM market_state_snapshots
                   WHERE instrument=? ORDER BY as_of DESC, created_at DESC LIMIT 1""",
                (instrument,),
            ).fetchone()
        return json.loads(row[0]) if row else None

    def counts(self) -> dict[str, int]:
        with sqlite3.connect(self.path) as db:
            return {
                "instruments": db.execute("SELECT COUNT(*) FROM instruments").fetchone()[0],
                "sync_runs": db.execute("SELECT COUNT(*) FROM data_sync_runs").fetchone()[0],
                "sync_cursors": db.execute("SELECT COUNT(*) FROM sync_cursors").fetchone()[0],
                "market_state_snapshots": db.execute("SELECT COUNT(*) FROM market_state_snapshots").fetchone()[0],
            }
