from types import SimpleNamespace

from decimal import Decimal

from market_intelligence.risk_snapshots import (
    build_account_snapshot,
    build_instrument_risk_snapshot,
    build_open_position_snapshot,
)


COMMON = {
    "source": "MT5_BROKER_CFD",
    "broker": "Example Broker",
    "server": "Demo Server",
    "account_scope": "local-account-pseudonym",
    "observed_at": "2026-11-24T06:00:00+00:00",
    "received_at": "2026-11-24T06:00:01+00:00",
    "freshness_status": "FRESH",
}


def test_account_snapshot_preserves_zero_and_distinguishes_missing_source():
    zero_account = SimpleNamespace(
        currency="USD", balance=0, equity=0, margin=0, margin_free=0,
        margin_level=0, leverage=100,
    )
    snapshot = build_account_snapshot(zero_account, **COMMON)

    assert snapshot.envelope.quality_status == "VALID"
    assert snapshot.balance == Decimal("0")
    assert snapshot.equity == Decimal("0")
    assert snapshot.margin_free == Decimal("0")

    missing = build_account_snapshot(None, **COMMON)
    assert missing.envelope.quality_status == "INVALID"
    assert "ACCOUNT_SOURCE_UNAVAILABLE" in missing.envelope.warnings
    assert missing.balance is None
    assert missing.envelope.missing_fields


def test_account_snapshot_does_not_discard_negative_equity():
    account = SimpleNamespace(
        currency="USD", balance=-10, equity=-15, margin=0, margin_free=0,
        margin_level=None, leverage=100,
    )
    snapshot = build_account_snapshot(account, **COMMON)

    assert snapshot.envelope.quality_status == "VALID"
    assert snapshot.equity == Decimal("-15")


def test_account_snapshot_identity_changes_with_account_scope():
    account = SimpleNamespace(
        currency="USD", balance=100, equity=100, margin=0, margin_free=100,
        margin_level=None, leverage=100,
    )
    first = build_account_snapshot(account, **COMMON)
    second = build_account_snapshot(
        account, **{**COMMON, "account_scope": "another-local-pseudonym"}
    )

    assert first.envelope.snapshot_id != second.envelope.snapshot_id


def valid_symbol_info(**overrides):
    values = {
        "point": 0.01,
        "digits": 2,
        "trade_tick_size": 0.01,
        "trade_tick_value": 1.0,
        "trade_tick_value_profit": 1.0,
        "trade_tick_value_loss": 1.0,
        "trade_contract_size": 100,
        "volume_min": 0.01,
        "volume_max": 100,
        "volume_step": 0.01,
        "trade_mode": 4,
        "trade_calc_mode": 1,
        "currency_base": "XAU",
        "currency_profit": "USD",
        "currency_margin": "USD",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


TICK_VALUE_METADATA = {
    "tick_value_currency": "USD",
    "tick_value_unit": "USD_PER_TICK_PER_LOT",
}


def test_instrument_snapshot_keeps_raw_and_loss_side_tick_values_separate():
    info = valid_symbol_info(trade_tick_value=2.0, trade_tick_value_loss=1.7)
    snapshot = build_instrument_risk_snapshot(info, symbol="XAUUSD", **COMMON, **TICK_VALUE_METADATA)

    assert snapshot.trade_tick_value_raw == Decimal("2.0")
    assert snapshot.trade_tick_value_loss == Decimal("1.7")
    assert snapshot.trade_tick_value_profit == Decimal("1.0")
    assert snapshot.envelope.quality_status == "VALID"


def test_instrument_snapshot_marks_missing_loss_tick_value_partial():
    info = valid_symbol_info(trade_tick_value_loss=None)
    snapshot = build_instrument_risk_snapshot(info, symbol="XAUUSD", **COMMON)

    assert snapshot.envelope.quality_status == "PARTIAL"
    assert "trade_tick_value_loss" in snapshot.envelope.missing_fields
    assert snapshot.trade_tick_value_raw == Decimal("1.0")
    assert snapshot.trade_tick_value_loss is None


def test_instrument_snapshot_rejects_incoherent_volume_bounds():
    info = valid_symbol_info(volume_min=1.0, volume_max=0.1)
    snapshot = build_instrument_risk_snapshot(info, symbol="XAUUSD", **COMMON)

    assert snapshot.envelope.quality_status == "INVALID"


def test_instrument_snapshot_rejects_nonpositive_loss_tick_value():
    info = valid_symbol_info(trade_tick_value_loss=0)
    snapshot = build_instrument_risk_snapshot(info, symbol="XAUUSD", **COMMON)

    assert snapshot.envelope.quality_status == "INVALID"


def test_positions_none_is_query_error_not_empty_positions():
    snapshot = build_open_position_snapshot(
        None, buy_type=0, sell_type=1, **COMMON
    )

    assert snapshot.query_status == "ERROR"
    assert snapshot.coverage == "PARTIAL"
    assert snapshot.positions_count is None
    assert snapshot.positions == ()


def test_empty_successful_positions_query_is_complete_zero_exposure_list():
    snapshot = build_open_position_snapshot(
        (), buy_type=0, sell_type=1, **COMMON
    )

    assert snapshot.query_status == "SUCCESS"
    assert snapshot.coverage == "COMPLETE"
    assert snapshot.positions_count == 0
    assert snapshot.positions == ()


def test_position_without_stop_keeps_stop_missing_and_does_not_invent_risk():
    position = SimpleNamespace(
        ticket=123, symbol="XAUUSD", type=0, volume=0.1,
        price_open=2000.0, price_current=2001.0, sl=0.0, tp=0.0,
        profit=10.0, swap=0.0, time=1795500000, time_update=1795500000,
    )
    snapshot = build_open_position_snapshot(
        (position,), buy_type=0, sell_type=1, **COMMON
    )

    assert snapshot.query_status == "SUCCESS"
    assert snapshot.coverage == "COMPLETE"
    assert snapshot.positions[0].side == "LONG"
    assert snapshot.positions[0].stop_loss_raw == Decimal("0.0")
    assert snapshot.positions[0].stop_loss is None
    assert snapshot.positions[0].stop_loss_status == "NOT_SET"


def test_position_with_missing_required_fields_marks_partial_coverage():
    position = SimpleNamespace(ticket=123, symbol="XAUUSD", type=7)
    snapshot = build_open_position_snapshot(
        (position,), buy_type=0, sell_type=1, **COMMON
    )

    assert snapshot.query_status == "SUCCESS"
    assert snapshot.coverage == "PARTIAL"
    assert snapshot.positions[0].side is None
    assert "volume" in snapshot.positions[0].missing_fields
    assert "price_open" in snapshot.positions[0].missing_fields
    assert snapshot.positions[0].stop_loss_status == "UNKNOWN"


def test_snapshot_timestamps_must_be_timezone_aware():
    account = SimpleNamespace(
        currency="USD", balance=100, equity=100, margin=0, margin_free=100,
        margin_level=None, leverage=100,
    )
    try:
        build_account_snapshot(account, **{**COMMON, "observed_at": "2026-11-24T06:00:00"})
    except ValueError as exc:
        assert "timezone-aware" in str(exc)
    else:
        raise AssertionError("Naive snapshot timestamp must fail closed")


def test_snapshot_identity_includes_observation_time_and_freshness():
    account = SimpleNamespace(
        currency="USD", balance=100, equity=100, margin=0, margin_free=100,
        margin_level=None, leverage=100,
    )
    first = build_account_snapshot(account, **COMMON)
    later = build_account_snapshot(
        account,
        **{**COMMON, "observed_at": "2026-11-24T06:01:00+00:00"},
    )
    stale = build_account_snapshot(
        account, **{**COMMON, "freshness_status": "STALE"}
    )

    assert first.envelope.snapshot_id != later.envelope.snapshot_id
    assert first.envelope.snapshot_id != stale.envelope.snapshot_id
    assert stale.envelope.freshness_status == "STALE"


def test_unsupported_freshness_status_is_rejected():
    account = SimpleNamespace(
        currency="USD", balance=100, equity=100, margin=0, margin_free=100,
        margin_level=None, leverage=100,
    )
    try:
        build_account_snapshot(
            account, **{**COMMON, "freshness_status": "RECENT"}
        )
    except ValueError as exc:
        assert "freshness status" in str(exc)
    else:
        raise AssertionError("Unknown freshness labels must fail closed")
