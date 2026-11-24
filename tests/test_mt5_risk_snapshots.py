from types import SimpleNamespace
import sys

import pytest

from market_intelligence.mt5_adapter import MT5Adapter, MT5Unavailable


def fake_symbol_info(symbol):
    return SimpleNamespace(
        point=0.01, digits=2, trade_tick_size=0.01,
        trade_tick_value=1.0, trade_tick_value_profit=1.0,
        trade_tick_value_loss=0.9, trade_contract_size=1.0,
        volume_min=0.01, volume_max=100.0, volume_step=0.01,
        trade_mode=4, trade_calc_mode=1,
        currency_base="USD", currency_profit="USD", currency_margin="USD",
    )


def test_read_risk_snapshots_reads_all_open_position_instruments(monkeypatch):
    calls = []
    positions = (
        SimpleNamespace(
            ticket=1, symbol="XAUUSD", type=0, volume=0.1,
            price_open=2000.0, price_current=2001.0, sl=0.0, tp=0.0,
            profit=10.0, swap=0.0, time=1795500000, time_update=1795500000,
        ),
        SimpleNamespace(
            ticket=2, symbol="NAS100", type=1, volume=0.2,
            price_open=25000.0, price_current=24990.0, sl=25050.0, tp=0.0,
            profit=20.0, swap=0.0, time=1795500000, time_update=1795500000,
        ),
    )

    fake = SimpleNamespace(
        POSITION_TYPE_BUY=0,
        POSITION_TYPE_SELL=1,
        account_info=lambda: SimpleNamespace(
            company="Broker", server="Demo", currency="USD",
            balance=1000.0, equity=1010.0, margin=10.0,
            margin_free=1000.0, margin_level=10100.0, leverage=100,
        ),
        positions_get=lambda: positions,
        symbol_info=lambda symbol: (
            calls.append(("symbol_info", symbol)) or fake_symbol_info(symbol)
        ),
    )
    monkeypatch.setitem(sys.modules, "MetaTrader5", fake)
    adapter = MT5Adapter()
    adapter.connected = True

    account, instruments, exposure = adapter.read_risk_snapshots(
        "XAUUSD",
        account_scope="test-account-pseudonym",
        tick_value_metadata_by_symbol={
            "XAUUSD": ("USD", "USD_PER_TICK_PER_LOT"),
            "NAS100": ("USD", "USD_PER_TICK_PER_LOT"),
        },
    )

    assert account.account_currency == "USD"
    assert tuple(item.symbol for item in instruments) == ("NAS100", "XAUUSD")
    assert exposure.query_status == "SUCCESS"
    assert exposure.positions_count == 2
    assert calls == [("symbol_info", "NAS100"), ("symbol_info", "XAUUSD")]


def test_read_risk_snapshots_requires_existing_connection(monkeypatch):
    fake = SimpleNamespace()
    monkeypatch.setitem(sys.modules, "MetaTrader5", fake)
    adapter = MT5Adapter()

    with pytest.raises(MT5Unavailable, match="non connesso"):
        adapter.read_risk_snapshots(
            "XAUUSD", account_scope="test-account-pseudonym"
        )



def test_account_context_omits_account_login(monkeypatch):
    fake = SimpleNamespace(
        terminal_info=lambda: SimpleNamespace(connected=True, name="MetaTrader 5"),
        account_info=lambda: SimpleNamespace(
            company="Broker", server="Demo", login=12345678, currency="USD",
        ),
    )
    monkeypatch.setitem(sys.modules, "MetaTrader5", fake)
    adapter = MT5Adapter()

    context = adapter.account_context()

    assert context == {
        "terminal_connected": True,
        "terminal_name": "MetaTrader 5",
        "company": "Broker",
        "server": "Demo",
        "currency": "USD",
    }
    assert "login" not in context
