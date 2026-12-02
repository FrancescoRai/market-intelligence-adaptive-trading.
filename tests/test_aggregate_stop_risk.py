from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.aggregate_stop_risk import assess_aggregate_stop_risk
from market_intelligence.risk_snapshots import build_instrument_risk_snapshot

def _env():
 return SimpleNamespace(quality_status="VALID",freshness_status="FRESH")
def _instrument():
 return SimpleNamespace(envelope=_env(),symbol="EURUSD",tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT",trade_tick_size=Decimal(".0001"),trade_tick_value_loss=Decimal("10"))
def _position():
 return SimpleNamespace(symbol="EURUSD",side="BUY",price_open=Decimal("1.1"),price_current=Decimal("1.095"),stop_loss=Decimal("1.09"),stop_loss_status="SET",volume=Decimal("1"))
def _exposure():
 return SimpleNamespace(envelope=_env(),query_status="SUCCESS",coverage="COMPLETE",positions=(_position(),))
def _account():
 return SimpleNamespace(account_currency="USD")
def test_calculates_stop_risk_with_verified_metadata():
 r=assess_aggregate_stop_risk(_account(),_exposure(),{"EURUSD":_instrument()},pending_orders_verified_absent=True)
 assert r.status=="PASS_FOR_RISK_REVIEW" and r.existing_stop_risk==Decimal("500")
def test_missing_stop_fail_closed():
 p=_position();p.stop_loss_status="MISSING"
 e=_exposure();e.positions=(p,)
 r=assess_aggregate_stop_risk(_account(),e,{"EURUSD":_instrument()},pending_orders_verified_absent=True)
 assert r.status=="INSUFFICIENT_DATA" and "POSITION_STOP_MISSING_OR_INVALID" in r.reason_codes
def test_currency_mismatch_fail_closed():
 i=_instrument();i.tick_value_currency="EUR"
 r=assess_aggregate_stop_risk(_account(),_exposure(),{"EURUSD":i},pending_orders_verified_absent=True)
 assert r.status=="INSUFFICIENT_DATA"
def test_limit_blocks_aggregate_risk():
 r=assess_aggregate_stop_risk(_account(),_exposure(),{"EURUSD":_instrument()},max_risk_amount=Decimal("499"),pending_orders_verified_absent=True)
 assert r.status=="BLOCKED" and "AGGREGATE_STOP_RISK_LIMIT_EXCEEDED" in r.reason_codes
def test_incomplete_exposure_blocks():
 e=_exposure();e.coverage="PARTIAL"
 r=assess_aggregate_stop_risk(_account(),e,{"EURUSD":_instrument()})
 assert r.status=="INSUFFICIENT_DATA"

def test_missing_pending_order_evidence_fails_closed():
 r=assess_aggregate_stop_risk(_account(),_exposure(),{"EURUSD":_instrument()})
 assert r.status=="INSUFFICIENT_DATA" and "PENDING_ORDER_RISK_NOT_VERIFIED" in r.reason_codes

def test_nonempty_pending_order_risk_fails_closed():
 r=assess_aggregate_stop_risk(_account(),_exposure(),{"EURUSD":_instrument()},pending_orders_present=True)
 assert r.status=="INSUFFICIENT_DATA" and "PENDING_ORDER_STOP_RISK_UNSUPPORTED" in r.reason_codes
