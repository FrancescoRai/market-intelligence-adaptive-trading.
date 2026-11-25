from decimal import Decimal
from types import SimpleNamespace

from market_intelligence.portfolio_stop_risk import evaluate_portfolio_stop_risk, evaluate_portfolio_stop_risk_from_sizing, portfolio_stop_risk_to_dict


def env(id="s",scope="A"):
    return SimpleNamespace(quality_status="VALID", freshness_status="FRESH",
        broker="B",server="S",account_scope=scope,snapshot_id=id)


def account():
    return SimpleNamespace(envelope=env("a"),equity=Decimal("10000"),account_currency="USD")


def instrument(symbol="XAUUSD"):
    return SimpleNamespace(envelope=env("i"),symbol=symbol,trade_tick_size=Decimal("0.1"),
        trade_tick_value_loss=Decimal("1"),tick_value_currency="USD",
        tick_value_unit="USD_PER_TICK_PER_LOT")


def position():
    return SimpleNamespace(ticket="1",symbol="XAUUSD",side="LONG",volume=Decimal("1"),
        price_current=Decimal("2000"),stop_loss=Decimal("1990"),
        stop_loss_status="SET",missing_fields=())


def exposure(positions=(position(),)):
    return SimpleNamespace(envelope=env("e"),query_status="SUCCESS",coverage="COMPLETE",
        positions_count=len(positions),positions=positions)


def test_open_stop_risk_and_candidate_within_limit():
    r=evaluate_portfolio_stop_risk(account(),exposure(),{"XAUUSD":instrument()},
        candidate_risk=Decimal("100"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    assert r.status=="WITHIN_LIMIT"
    assert r.open_stop_risk==Decimal("100")
    assert r.combined_stop_risk==Decimal("200")


def test_combined_risk_exceeds_limit_blocks():
    r=evaluate_portfolio_stop_risk(account(),exposure(),{"XAUUSD":instrument()},
        candidate_risk=Decimal("150"),max_combined_risk_fraction=Decimal("0.01"),
        pending_orders_verified_absent=True)
    assert r.status=="BLOCKED"
    assert "COMBINED_STOP_RISK_LIMIT_EXCEEDED" in r.reason_codes


def test_pending_order_risk_missing_fails_closed():
    r=evaluate_portfolio_stop_risk(account(),exposure(),{"XAUUSD":instrument()},
        candidate_risk=Decimal("100"),max_combined_risk_fraction=Decimal("0.02"))
    assert r.status=="INSUFFICIENT_DATA"
    assert "PENDING_ORDER_RISK_NOT_VERIFIED" in r.reason_codes


def test_instrument_missing_fails_closed():
    r=evaluate_portfolio_stop_risk(account(),exposure(),{},
        candidate_risk=Decimal("100"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    assert r.status=="INSUFFICIENT_DATA"
    assert "INSTRUMENT_SNAPSHOT_MISSING" in r.reason_codes


def test_stop_risk_uses_current_price_to_stop_distance():
    p=position()
    p.price_current=Decimal("1995")
    r=evaluate_portfolio_stop_risk(account(),exposure((p,)),{"XAUUSD":instrument()},
        candidate_risk=Decimal("0"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    assert r.open_stop_risk==Decimal("50")


def test_duplicate_position_ticket_invalidates_aggregation():
    p1=position()
    p2=position()
    p2.symbol='XAUUSD'
    r=evaluate_portfolio_stop_risk(account(),exposure((p1,p2)),{"XAUUSD":instrument()},
        candidate_risk=Decimal("0"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    assert r.status=="INSUFFICIENT_DATA"
    assert r.open_stop_risk is None
    assert "POSITION_TICKET_DUPLICATE" in r.reason_codes


def test_instrument_key_and_symbol_must_match_position():
    wrong=instrument()
    wrong.symbol="OTHER"
    r=evaluate_portfolio_stop_risk(account(),exposure(),{"XAUUSD":wrong},
        candidate_risk=Decimal("0"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    assert r.status=="INSUFFICIENT_DATA"
    assert r.open_stop_risk is None
    assert "INSTRUMENT_SYMBOL_MISMATCH" in r.reason_codes


def test_sizing_bridge_rejects_non_candidate_status():
    sizing=SimpleNamespace(status="REJECTED",estimated_loss_at_candidate=None,account_snapshot_id="a")
    r=evaluate_portfolio_stop_risk_from_sizing(account(),exposure(),{"XAUUSD":instrument()},sizing,
        max_combined_risk_fraction=Decimal("0.02"),pending_orders_verified_absent=True)
    assert r.status=="INSUFFICIENT_DATA"
    assert "CANDIDATE_SIZING_NOT_APPROVED" in r.reason_codes


def test_sizing_bridge_requires_same_account_snapshot():
    sizing=SimpleNamespace(status="SIZED_CANDIDATE",estimated_loss_at_candidate=Decimal("100"),account_snapshot_id="different")
    r=evaluate_portfolio_stop_risk_from_sizing(account(),exposure(),{"XAUUSD":instrument()},sizing,
        max_combined_risk_fraction=Decimal("0.02"),pending_orders_verified_absent=True)
    assert r.status=="INSUFFICIENT_DATA"
    assert "CANDIDATE_ACCOUNT_SNAPSHOT_MISMATCH" in r.reason_codes


def test_report_serialization_uses_decimal_strings_and_schema():
    r=evaluate_portfolio_stop_risk(account(),exposure(),{"XAUUSD":instrument()},
        candidate_risk=Decimal("100"),max_combined_risk_fraction=Decimal("0.02"),
        pending_orders_verified_absent=True)
    report=portfolio_stop_risk_to_dict(r)
    assert report["schema_version"]=="portfolio-stop-risk-1"
    assert report["combined_stop_risk"]=="200"
    assert report["equity"]=="10000"
