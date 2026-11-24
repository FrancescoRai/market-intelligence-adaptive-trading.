from types import SimpleNamespace

from market_intelligence.storage import SQLiteStore


def test_record_instrument_maps_mt5_trade_contract_size(tmp_path):
    database = tmp_path / "instrument.sqlite"
    store = SQLiteStore(database)
    store.initialize()

    info = SimpleNamespace(
        description="Gold",
        currency_base="XAU",
        currency_profit="USD",
        currency_margin="USD",
        trade_contract_size=100.0,
        trade_tick_size=0.01,
        trade_tick_value=1.0,
        volume_min=0.01,
        volume_max=100.0,
        volume_step=0.01,
        digits=2,
        trade_mode=4,
    )
    store.record_instrument(
        broker="Example Broker",
        server="Demo",
        symbol="XAUUSD",
        info=info,
        observed_at="2026-11-24T06:00:00+00:00",
    )

    import sqlite3

    with sqlite3.connect(database) as connection:
        row = connection.execute(
            "SELECT contract_size FROM instruments WHERE broker=? AND server=? AND symbol=?",
            ("Example Broker", "Demo", "XAUUSD"),
        ).fetchone()

    assert row == (100.0,)
