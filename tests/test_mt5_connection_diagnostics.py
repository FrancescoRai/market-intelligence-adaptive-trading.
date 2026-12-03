import json
import types

import pytest

from market_intelligence.mt5_adapter import (
    MT5Adapter,
    MT5Unavailable,
    classify_mt5_error,
)


@pytest.mark.parametrize(
    ("code", "category"),
    [(-10005, "IPC_TIMEOUT"), (-6, "AUTHORIZATION_FAILED"), (-10003, "IPC_INITIALIZATION_FAILED")],
)
def test_mt5_error_codes_map_to_stable_categories(code, category):
    actual_code, actual_category, message = classify_mt5_error(
        (code, "vendor text may contain private details")
    )
    assert (actual_code, actual_category) == (code, category)
    assert message


def test_mt5_error_classifier_rejects_untrusted_vendor_text():
    code, category, message = classify_mt5_error((-6, "account=secret server=private"))
    assert (code, category) == (-6, "AUTHORIZATION_FAILED")
    assert "secret" not in message
    assert "private" not in message


def test_mt5_connect_failure_retains_only_numeric_error_code(monkeypatch):
    import sys
    calls = {}
    fake = types.SimpleNamespace(
        initialize=lambda **kwargs: calls.update(kwargs) or False,
        last_error=lambda: (-10005, "vendor diagnostic"),
    )
    monkeypatch.setitem(sys.modules, "MetaTrader5", fake)
    adapter = MT5Adapter()
    with pytest.raises(MT5Unavailable, match="IPC_TIMEOUT") as error:
        adapter.connect()
    assert error.value.error_code == -10005
    assert "vendor diagnostic" not in str(error.value)
    assert calls["timeout"] == 15_000


def test_mt5_check_cli_does_not_expose_broker_context_on_success(monkeypatch, capsys):
    from market_intelligence import cli

    class FakeAdapter:
        def __init__(self, _):
            pass

        def connect(self):
            pass

        def account_context(self):
            return {"company": "PRIVATE_BROKER", "server": "PRIVATE_SERVER", "currency": "USD"}

        def close(self):
            pass

    monkeypatch.setattr(cli, "settings", types.SimpleNamespace(mt5_terminal_path=None))
    monkeypatch.setattr("market_intelligence.mt5_adapter.MT5Adapter", FakeAdapter)
    assert cli.cmd_mt5_check(None) == 0
    output = capsys.readouterr().out
    assert "PRIVATE_BROKER" not in output
    assert "PRIVATE_SERVER" not in output
    assert json.loads(output)["order_submission_allowed"] is False


def test_mt5_check_cli_reports_sanitized_connection_failure(monkeypatch, capsys):
    from market_intelligence import cli

    class FakeAdapter:
        def __init__(self, _):
            pass

        def connect(self):
            raise MT5Unavailable("sanitized failure", error_code=-6)

        def close(self):
            pass

    monkeypatch.setattr(cli, "settings", types.SimpleNamespace(mt5_terminal_path=None))
    monkeypatch.setattr("market_intelligence.mt5_adapter.MT5Adapter", FakeAdapter)
    assert cli.cmd_mt5_check(None) == 2
    result = json.loads(capsys.readouterr().out)
    assert result["error_code"] == -6
    assert result["error_category"] == "AUTHORIZATION_FAILED"
    assert result["live_trading_enabled"] is False
