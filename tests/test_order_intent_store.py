import pytest
from src.market_intelligence.offline_order_intent import create_intent
from src.market_intelligence.order_intent_store import OrderIntentEventStore,OrderIntentStoreError
def draft():
 return create_intent(intent_id="ord-1",instrument="EURUSD",side="BUY",created_at="2026-12-01T10:00:00Z",decision_id="dec-1",scenario_id="sc-1",order_type="LIMIT_REVIEW",quantity=0.1,limit_price=1.05)
def test_append_only_lifecycle_and_reconciliation(tmp_path):
 store=OrderIntentEventStore(tmp_path/"orders.db");store.initialize(draft())
 one=store.transition("ord-1",to_status="REVIEWED",at="2026-12-01T10:05:00Z",reason="operator review",expected_version=1)
 two=store.transition("ord-1",to_status="PAPER_QUEUED",at="2026-12-01T10:06:00Z",reason="paper queue review",expected_version=2)
 assert one["status"]=="REVIEWED" and two["version"]==3
 assert store.verify("ord-1")["status"]=="VALID"
 past=store.reconcile(as_of="2026-12-01T10:05:30Z")
 assert past["intents"][0]["status"]=="REVIEWED"
def test_optimistic_version_and_illegal_transition_rejected(tmp_path):
 store=OrderIntentEventStore(tmp_path/"orders.db");store.initialize(draft())
 with pytest.raises(OrderIntentStoreError,match="version conflict"):
  store.transition("ord-1",to_status="REVIEWED",at="2026-12-01T10:05:00Z",reason="review",expected_version=9)
 with pytest.raises(Exception):
  store.transition("ord-1",to_status="PAPER_OPEN",at="2026-12-01T10:05:00Z",reason="skip state",expected_version=1)
def test_time_regression_and_naive_time_rejected(tmp_path):
 store=OrderIntentEventStore(tmp_path/"orders.db");store.initialize(draft())
 with pytest.raises(OrderIntentStoreError,match="event time regression"):
  store.transition("ord-1",to_status="REVIEWED",at="2026-12-01T09:00:00Z",reason="review",expected_version=1)
 with pytest.raises(OrderIntentStoreError,match="timezone-aware"):
  store.reconcile(as_of="2026-12-01T10:00:00")

def test_store_rejects_timestamp_mismatch_between_journal_and_snapshot(tmp_path):
    store = OrderIntentEventStore(tmp_path / "orders.db")
    store.initialize(draft())
    with store._db() as connection:
        connection.execute("DROP TRIGGER order_intent_events_no_update")
        connection.execute("UPDATE order_intent_events SET event_at=? WHERE intent_id=?",
                           ("2026-12-01T10:01:00Z", "ord-1"))
    assert store.verify("ord-1")["status"] == "INVALID"

def test_store_detects_database_intent_id_column_tampering(tmp_path):
    store = OrderIntentEventStore(tmp_path / "orders.db")
    store.initialize(draft())
    with store._db() as connection:
        connection.execute("DROP TRIGGER order_intent_events_no_update")
        connection.execute("UPDATE order_intent_events SET intent_id=? WHERE intent_id=?",
                           ("other-id", "ord-1"))
    result = store.verify("other-id")
    assert result["status"] == "INVALID"
