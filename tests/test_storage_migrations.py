"""Deterministic schema-registry tests. Written but intentionally not executed."""
import sqlite3

import pytest

from market_intelligence.storage import SQLiteStore, _canonical_sql_tokens, _fingerprint_matches, _has_check_constraint, _normalize_default


def test_default_normalization_preserves_quoted_whitespace():
    assert _normalize_default("( 'a b' )") == "'a b'"
    assert _normalize_default("(strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))") == "strftime('%Y-%m-%dT%H:%M:%fZ','now')"
    assert _normalize_default("('a  b')") != _normalize_default("('ab')")



def create_legacy_database(path, stage):
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
        );
        CREATE TABLE instruments (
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
        CREATE TABLE data_sync_runs (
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
        CREATE INDEX idx_sync_symbol_time
            ON data_sync_runs(symbol, timeframe, started_at);
        INSERT INTO schema_migrations(version) VALUES (1);
        """
    )
    if stage in {"S2", "S2_MS"}:
        connection.executescript(
            """
            CREATE TABLE sync_cursors (
                source TEXT NOT NULL,
                symbol TEXT NOT NULL,
                timeframe TEXT NOT NULL,
                last_closed_bar_time TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (source, symbol, timeframe)
            );
            INSERT INTO schema_migrations(version) VALUES (2);
            """
        )
    if stage == "S2_MS":
        connection.executescript(
            """
            CREATE TABLE market_state_snapshots (
                snapshot_id TEXT PRIMARY KEY,
                instrument TEXT NOT NULL,
                as_of TEXT NOT NULL,
                schema_version TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX idx_market_state_instrument_time
                ON market_state_snapshots(instrument, as_of);
            """
        )
    connection.execute(
        """INSERT INTO instruments
           (broker, server, symbol, observed_at)
           VALUES ('Broker', 'Demo', 'XAUUSD', '2026-01-01T00:00:00Z')"""
    )
    connection.execute(
        """INSERT INTO data_sync_runs
           (source, symbol, timeframe, requested_bars, received_bars,
            status, started_at)
           VALUES ('MT5_BROKER_CFD', 'XAUUSD', 'M15', 100, 50,
                   'SUCCESS', '2026-01-01T00:00:00Z')"""
    )
    if stage in {"S2", "S2_MS"}:
        connection.execute(
            """INSERT INTO sync_cursors
               (source, symbol, timeframe, last_closed_bar_time, updated_at)
               VALUES ('MT5_BROKER_CFD', 'XAUUSD', 'M15',
                       '2026-01-01T00:00:00Z', '2026-01-01T00:01:00Z')"""
        )
    if stage == "S2_MS":
        connection.execute(
            """INSERT INTO market_state_snapshots
               (snapshot_id, instrument, as_of, schema_version, payload_json, created_at)
               VALUES ('snapshot-1', 'XAUUSD', '2026-01-01T00:00:00Z',
                       '0.2.0', '{"instrument":"XAUUSD"}', '2026-01-01T00:01:00Z')"""
        )
    connection.commit()
    connection.close()


def migration_versions(path):
    with sqlite3.connect(path) as connection:
        return tuple(row[0] for row in connection.execute(
            "SELECT version FROM schema_migrations ORDER BY version"
        ))


def test_empty_database_bootstraps_through_registry(tmp_path):
    database = tmp_path / "empty.sqlite"
    store = SQLiteStore(database)

    store.initialize()

    assert migration_versions(database) == (1, 2, 3)
    assert store.counts() == {
        "instruments": 0,
        "sync_runs": 0,
        "sync_cursors": 0,
        "market_state_snapshots": 0,
    }


@pytest.mark.parametrize(
    ("stage", "expected_versions", "expected_cursor_count", "expected_snapshot_count"),
    [
        ("S1", (1, 2, 3), 0, 0),
        ("S2", (1, 2, 3), 1, 0),
        ("S2_MS", (1, 2, 3), 1, 1),
    ],
)
def test_legacy_schemas_upgrade_or_adopt_without_data_loss(
    tmp_path, stage, expected_versions, expected_cursor_count, expected_snapshot_count
):
    database = tmp_path / f"{stage}.sqlite"
    create_legacy_database(database, stage)
    store = SQLiteStore(database)

    store.initialize()

    assert migration_versions(database) == expected_versions
    counts = store.counts()
    assert counts["instruments"] == 1
    assert counts["sync_runs"] == 1
    assert counts["sync_cursors"] == expected_cursor_count
    assert counts["market_state_snapshots"] == expected_snapshot_count
    with sqlite3.connect(database) as connection:
        if expected_snapshot_count:
            assert connection.execute(
                "SELECT payload_json FROM market_state_snapshots WHERE snapshot_id='snapshot-1'"
            ).fetchone()[0] == '{"instrument":"XAUUSD"}'


def test_current_schema_initialization_is_idempotent(tmp_path):
    database = tmp_path / "current.sqlite"
    store = SQLiteStore(database)
    store.initialize()
    before = migration_versions(database)

    store.initialize()

    assert before == (1, 2, 3)
    assert migration_versions(database) == before


def test_ambiguous_partial_schema_fails_closed_without_mutation(tmp_path):
    database = tmp_path / "partial.sqlite"
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE instruments (id INTEGER PRIMARY KEY)")
    with sqlite3.connect(database) as connection:
        before = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()

    with pytest.raises(RuntimeError, match="schema_migrations|Ambiguous"):
        SQLiteStore(database).initialize()

    with sqlite3.connect(database) as connection:
        after = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()
    assert after == before


def test_future_schema_version_fails_closed_without_downgrade(tmp_path):
    database = tmp_path / "future.sqlite"
    create_legacy_database(database, "S2_MS")
    with sqlite3.connect(database) as connection:
        connection.execute("INSERT INTO schema_migrations(version) VALUES (4)")

    with pytest.raises(RuntimeError, match="newer"):
        SQLiteStore(database).initialize()

    assert migration_versions(database) == (1, 2, 4)


def test_marker_and_structure_disagreement_fails_closed(tmp_path):
    database = tmp_path / "marker-mismatch.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("INSERT INTO schema_migrations(version) VALUES (2)")

    with pytest.raises(RuntimeError, match="Ambiguous|disagree"):
        SQLiteStore(database).initialize()

    assert migration_versions(database) == (1, 2)


def test_unexpected_index_fails_closed_without_schema_repair(tmp_path):
    database = tmp_path / "unexpected-index.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE INDEX unexpected_idx ON instruments(symbol)")
        before = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()

    with pytest.raises(RuntimeError, match="Ambiguous"):
        SQLiteStore(database).initialize()

    with sqlite3.connect(database) as connection:
        after = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()
    assert after == before


def test_failed_migration_rolls_back_ddl_and_markers(tmp_path, monkeypatch):
    import market_intelligence.storage as storage

    database = tmp_path / "rollback.sqlite"

    def fail_after_v2_table_creation(connection):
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
        raise RuntimeError("injected migration failure")

    monkeypatch.setattr(
        storage,
        "_MIGRATIONS",
        (
            (1, storage._migration_v1),
            (2, fail_after_v2_table_creation),
            (3, storage._migration_v3),
        ),
    )

    with pytest.raises(RuntimeError, match="injected migration failure"):
        SQLiteStore(database).initialize()

    with sqlite3.connect(database) as connection:
        objects = connection.execute(
            "SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
    assert objects == []



def test_negative_migration_marker_fails_closed(tmp_path):
    database = tmp_path / "negative-marker.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("INSERT INTO schema_migrations(version) VALUES (-1)")

    with pytest.raises(RuntimeError, match="markers and structural fingerprint disagree"):
        SQLiteStore(database).initialize()

    assert migration_versions(database) == (-1, 1)


def test_index_collation_mismatch_fails_closed(tmp_path):
    database = tmp_path / "index-collation.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("DROP INDEX idx_sync_symbol_time")
        connection.execute(
            """CREATE INDEX idx_sync_symbol_time
               ON data_sync_runs(symbol COLLATE NOCASE, timeframe, started_at)"""
        )

    with pytest.raises(RuntimeError, match="Ambiguous"):
        SQLiteStore(database).initialize()


def test_unexpected_check_constraint_fails_closed_without_mutation(tmp_path):
    database = tmp_path / "unexpected-check.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("ALTER TABLE instruments RENAME TO old_instruments")
        connection.execute(
            """CREATE TABLE instruments (
                id INTEGER PRIMARY KEY,
                broker TEXT NOT NULL CHECK (broker <> ''),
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
            """INSERT INTO instruments
               SELECT id, broker, server, symbol, description, currency_base,
                      currency_profit, currency_margin, contract_size, tick_size,
                      tick_value, volume_min, volume_max, volume_step, digits,
                      trade_mode, observed_at
               FROM old_instruments"""
        )
        connection.execute("DROP TABLE old_instruments")
        before = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()

    with pytest.raises(RuntimeError, match="Ambiguous"):
        SQLiteStore(database).initialize()

    with sqlite3.connect(database) as connection:
        after = connection.execute(
            "SELECT type, name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()
    assert after == before


def test_check_scanner_ignores_quoted_text_and_sql_comments(tmp_path):
    database = tmp_path / "check-scanner-comments.sqlite"
    with sqlite3.connect(database) as connection:
        connection.execute(
            """CREATE TABLE sample -- CHECK (this is only a comment)
               (value TEXT DEFAULT 'CHECK (this is only a literal)')"""
        )
        assert _has_check_constraint(connection, "sample") is False


def test_check_scanner_detects_real_table_constraint(tmp_path):
    database = tmp_path / "check-scanner-real.sqlite"
    with sqlite3.connect(database) as connection:
        connection.execute(
            "CREATE TABLE sample (value TEXT, CHECK (length(value) > 0))"
        )
        assert _has_check_constraint(connection, "sample") is True


def test_fingerprint_rejects_unindexed_column_collation_change(tmp_path):
    database = tmp_path / "column-collation.sqlite"
    create_legacy_database(database, "S1")
    with sqlite3.connect(database) as connection:
        connection.execute("ALTER TABLE instruments RENAME TO old_instruments")
        connection.execute(
            """CREATE TABLE instruments (
                id INTEGER PRIMARY KEY,
                broker TEXT NOT NULL,
                server TEXT,
                symbol TEXT NOT NULL,
                description TEXT COLLATE NOCASE,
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
            """INSERT INTO instruments
               SELECT id, broker, server, symbol, description, currency_base,
                      currency_profit, currency_margin, contract_size, tick_size,
                      tick_value, volume_min, volume_max, volume_step, digits,
                      trade_mode, observed_at
               FROM old_instruments"""
        )
        connection.execute("DROP TABLE old_instruments")
        assert _fingerprint_matches(connection, 1) is False



def test_canonical_ddl_tokens_preserve_string_literal_case():
    assert _canonical_sql_tokens("CREATE TABLE t (v TEXT DEFAULT 'Ab')") != (
        _canonical_sql_tokens("CREATE TABLE t (v TEXT DEFAULT 'ab')")
    )
    assert _canonical_sql_tokens("CREATE TABLE T (V TEXT)") == (
        _canonical_sql_tokens("create table t (v text)")
    )


def test_canonical_ddl_tokens_preserve_case_in_quoted_tokens():
    assert _canonical_sql_tokens('CREATE TABLE "T" (v TEXT DEFAULT "Ab")') != (
        _canonical_sql_tokens('CREATE TABLE "T" (v TEXT DEFAULT "ab")')
    )


@pytest.mark.parametrize("stage", ["S2", "S2_MS"])
def test_failed_v3_migration_rolls_back_creation_or_adoption(
    tmp_path, monkeypatch, stage
):
    import market_intelligence.storage as storage

    database = tmp_path / f"rollback-v3-{stage}.sqlite"
    create_legacy_database(database, stage)

    with sqlite3.connect(database) as connection:
        before_objects = connection.execute(
            "SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()
        before_snapshot_rows = (
            connection.execute(
                "SELECT * FROM market_state_snapshots ORDER BY snapshot_id"
            ).fetchall()
            if stage == "S2_MS"
            else None
        )

    original_v3 = storage._migration_v3

    def fail_after_v3(connection):
        original_v3(connection)
        raise RuntimeError("injected v3 failure")

    monkeypatch.setattr(
        storage,
        "_MIGRATIONS",
        (
            (1, storage._migration_v1),
            (2, storage._migration_v2),
            (3, fail_after_v3),
        ),
    )

    with pytest.raises(RuntimeError, match="injected v3 failure"):
        SQLiteStore(database).initialize()

    with sqlite3.connect(database) as connection:
        after_objects = connection.execute(
            "SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name"
        ).fetchall()
        assert after_objects == before_objects
        assert tuple(
            row[0] for row in connection.execute(
                "SELECT version FROM schema_migrations ORDER BY version"
            )
        ) == (1, 2)
        if stage == "S2_MS":
            assert connection.execute(
                "SELECT * FROM market_state_snapshots ORDER BY snapshot_id"
            ).fetchall() == before_snapshot_rows
        else:
            assert connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='market_state_snapshots'"
            ).fetchone() is None
