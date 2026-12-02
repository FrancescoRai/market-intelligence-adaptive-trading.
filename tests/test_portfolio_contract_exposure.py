from decimal import Decimal
import pytest

from market_intelligence.offline_order_intent import create_intent
from market_intelligence.order_intent_store import OrderIntentEventStore
from market_intelligence.paper_execution_engine import PaperExecutionEngine, PaperExecutionJournal, PaperExecutionPolicy
from market_intelligence.portfolio_contract_exposure import build_portfolio_contract_exposure


AS_OF = "2026-12-02T10:15:00Z"


def forex_inputs():
    return {
        "instrument_specs": {
            "EURUSD": {
                "calculation_mode": "FOREX", "base_currency": "EUR",
                "quote_currency": "USD", "contract_size": "100000",
                "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "spec-eurusd",
                "observed_at": AS_OF,
            }
        },
        "marks": {
            "EURUSD": {
                "price": "1.1", "observed_at": AS_OF,
                "source": "closed-market-bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-eurusd",
            }
        },
        "fx_snapshots": [{
            "base_currency": "EUR", "quote_currency": "USD", "rate": "1.1",
            "observed_at": AS_OF, "source": "fx-reference", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "fx-eurusd",
        }],
    }




def position_snapshot(rows, *, observed_at=AS_OF):
    return {
        "status": "VALID", "quality_status": "VALID", "freshness_status": "FRESH",
        "query_status": "SUCCESS", "coverage": "COMPLETE", "complete": True,
        "observed_at": observed_at, "source": "broker-position-query",
        "snapshot_id": "broker-positions-snapshot",
        "positions_count": len(rows), "positions": rows,
    }


def queued_intent(tmp_path, *, quantity="2", target_price=None):
    db = tmp_path / "orders.sqlite"
    store = OrderIntentEventStore(db)
    intent = create_intent(
        intent_id="paper-eurusd-1", instrument="EURUSD", side="BUY",
        created_at="2026-12-02T09:00:00Z", decision_id="decision-1",
        scenario_id="scenario-1", order_type="MARKET_REVIEW", quantity=quantity, target_price=target_price,
    )
    store.initialize(intent)
    reviewed = store.transition("paper-eurusd-1", to_status="REVIEWED",
        at="2026-12-02T09:01:00Z", reason="operator review", expected_version=1)
    store.transition("paper-eurusd-1", to_status="PAPER_QUEUED",
        at="2026-12-02T09:02:00Z", reason="paper queue", expected_version=reviewed["version"])
    return db, store


def test_forex_exposure_splits_open_partial_fill_and_pending_residual(tmp_path):
    orders_db, store = queued_intent(tmp_path)
    sim = PaperExecutionEngine(
        order_store=store, journal_path=tmp_path / "paper-execution.sqlite",
        policy=PaperExecutionPolicy(),
    )
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-m15-1",
        "open_time": "2026-12-02T10:00:00Z", "close_time": AS_OF,
        "open": "1.1", "high": "1.101", "low": "1.099", "close": "1.1005",
        "available_quantity": "0.5",
    })
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"],
        open_positions_snapshot=position_snapshot([{
            "position_id": "broker-position-10", "instrument": "EURUSD",
            "side": "LONG", "quantity": "0.1", "observed_at": AS_OF,
            "source": "broker-position-snapshot", "snapshot_id": "positions-10",
        }]),
        order_intent_store_path=orders_db,
        paper_execution_journal_path=tmp_path / "paper-execution.sqlite",
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert result["pending_order_count"] == 1
    assert result["filled_paper_order_count"] == 1
    eur = result["native_exposure_by_currency"]["EUR"]
    usd = result["native_exposure_by_currency"]["USD"]
    assert Decimal(eur["open_net"]) == Decimal("60000.0")
    assert Decimal(eur["pending_net"]) == Decimal("150000.0")
    assert Decimal(eur["combined_net"]) == Decimal("210000.0")
    assert Decimal(usd["combined_net"]) == Decimal("-231000.00")
    assert Decimal(result["account_currency_equivalent"]["combined_net"]) == Decimal("0.00")
    assert Decimal(result["account_currency_equivalent"]["combined_gross"]) == Decimal("462000.00")


def test_linear_cfd_exposure_uses_explicit_contract_size(tmp_path):
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs={
            "XAUUSD": {
                "calculation_mode": "LINEAR_CFD", "quote_currency": "USD",
                "contract_size": "100", "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH",
                "snapshot_id": "spec-xauusd", "observed_at": AS_OF,
            }
        },
        marks={"XAUUSD": {
            "price": "2000", "observed_at": AS_OF,
            "source": "closed-market-bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-xauusd",
        }},
        open_positions_snapshot=position_snapshot([{
            "position_id": "gold-position-1", "instrument": "XAUUSD",
            "side": "LONG", "quantity": "0.2", "observed_at": AS_OF,
            "source": "broker-position-snapshot", "snapshot_id": "positions-gold",
        }]),
        pending_orders_verified_absent=True,
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert Decimal(result["native_exposure_by_currency"]["USD"]["combined_net"]) == Decimal("40000.0")
    assert Decimal(result["account_currency_equivalent"]["combined_gross"]) == Decimal("40000.0")


def test_missing_fx_conversion_blocks_account_currency_value(tmp_path):
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="CHF",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"],
        open_positions_snapshot=position_snapshot([{
            "position_id": "position-1", "instrument": "EURUSD", "side": "LONG",
            "quantity": "1", "observed_at": AS_OF, "source": "broker",
            "snapshot_id": "position-snapshot",
        }]),
        pending_orders_verified_absent=True,
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("FX_CONVERSION_UNAVAILABLE_OR_STALE" in reason for reason in result["reason_codes"])
    assert result["account_currency_equivalent"]["combined_net"] is None


def test_stale_mark_and_missing_pending_state_fail_closed():
    inputs = forex_inputs()
    inputs["marks"]["EURUSD"]["observed_at"] = "2026-12-02T09:00:00Z"
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], max_market_data_age_seconds=60,
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert "PAPER_ORDER_STATE_NOT_PROVIDED_OR_VERIFIED_ABSENT" in result["reason_codes"]
    assert any("MARKET_MARK_STALE_OR_FUTURE" in reason for reason in result["reason_codes"])


def test_paper_fills_require_execution_journal(tmp_path):
    orders_db, _ = queued_intent(tmp_path)
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], order_intent_store_path=orders_db,
        paper_execution_journal_path=tmp_path / "missing.sqlite",
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert "PAPER_EXECUTION_JOURNAL_REQUIRED_FOR_RECONCILIATION" in result["reason_codes"]


def test_duplicate_contract_metadata_and_reserved_position_ids_rejected():
    inputs = forex_inputs()
    positions = [{
        "position_id": "paper-fill:paper-eurusd-1", "instrument": "EURUSD",
        "side": "LONG", "quantity": "1", "observed_at": AS_OF,
        "source": "fixture", "snapshot_id": "fixture-position",
    }]
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], open_positions_snapshot=position_snapshot(positions),
        pending_orders_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert "OPEN_POSITION_ID_MISSING_DUPLICATE_OR_RESERVED" in result["reason_codes"]


def test_paper_closed_state_without_exit_reconciliation_blocks(tmp_path):
    orders_db, store = queued_intent(tmp_path, quantity="1")
    journal_path = tmp_path / "paper-execution.sqlite"
    sim = PaperExecutionEngine(order_store=store, journal_path=journal_path, policy=PaperExecutionPolicy())
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-close-1",
        "open_time": "2026-12-02T10:00:00Z", "close_time": AS_OF,
        "open": "1.1", "high": "1.101", "low": "1.099", "close": "1.1005",
        "available_quantity": "1",
    })
    current = store.get("paper-eurusd-1")
    store.transition("paper-eurusd-1", to_status="PAPER_CLOSED",
        at="2026-12-02T10:16:00Z", reason="administrative closure without exit ledger",
        expected_version=current["version"])
    inputs = forex_inputs()
    inputs["instrument_specs"]["EURUSD"]["observed_at"] = "2026-12-02T10:17:00Z"
    inputs["marks"]["EURUSD"]["observed_at"] = "2026-12-02T10:17:00Z"
    inputs["fx_snapshots"][0]["observed_at"] = "2026-12-02T10:17:00Z"
    result = build_portfolio_contract_exposure(
        as_of="2026-12-02T10:17:00Z", account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], order_intent_store_path=orders_db,
        paper_execution_journal_path=journal_path,
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("PAPER_CLOSED_POSITION_EXIT_NOT_RECONCILED" in x for x in result["reason_codes"])


def test_paper_closed_position_with_exit_journal_reconciles_to_zero_exposure(tmp_path):
    orders_db, store = queued_intent(tmp_path, quantity="1", target_price="1.101")
    journal_path = tmp_path / "paper-execution.sqlite"
    sim = PaperExecutionEngine(order_store=store, journal_path=journal_path, policy=PaperExecutionPolicy())
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-open-1",
        "open_time": "2026-12-02T10:00:00Z", "close_time": AS_OF,
        "open": "1.1", "high": "1.101", "low": "1.099", "close": "1.1005",
        "available_quantity": "1",
    })
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-exit-1",
        "open_time": AS_OF, "close_time": "2026-12-02T10:30:00Z",
        "open": "1.1005", "high": "1.102", "low": "1.1", "close": "1.1015",
        "available_quantity": "1",
    })
    inputs = forex_inputs()
    for evidence in (inputs["instrument_specs"]["EURUSD"], inputs["marks"]["EURUSD"], inputs["fx_snapshots"][0]):
        evidence["observed_at"] = "2026-12-02T10:31:00Z"
    result = build_portfolio_contract_exposure(
        as_of="2026-12-02T10:31:00Z", account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"], fx_snapshots=inputs["fx_snapshots"],
        order_intent_store_path=orders_db, paper_execution_journal_path=journal_path,
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert result["filled_paper_order_count"] == 0
    assert all(Decimal(item["open_net"]) == 0 for item in result["native_exposure_by_currency"].values())
    assert store.get("paper-eurusd-1")["status"] == "PAPER_CLOSED"


def test_partial_entry_exit_cancels_residual_and_exposure_reconciles_to_zero(tmp_path):
    orders_db, store = queued_intent(tmp_path, quantity="1", target_price="1.101")
    journal_path = tmp_path / "paper-execution.sqlite"
    sim = PaperExecutionEngine(order_store=store, journal_path=journal_path, policy=PaperExecutionPolicy())
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-partial-entry",
        "open_time": "2026-12-02T10:00:00Z", "close_time": AS_OF,
        "open": "1.1", "high": "1.1005", "low": "1.0995", "close": "1.1002",
        "available_quantity": "0.4",
    })
    sim.process_bar({
        "instrument": "EURUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-depth-fixture", "bar_id": "eurusd-partial-exit",
        "open_time": AS_OF, "close_time": "2026-12-02T10:30:00Z",
        "open": "1.1005", "high": "1.102", "low": "1.1", "close": "1.1015",
        "available_quantity": "0.4",
    })
    assert store.get("paper-eurusd-1")["status"] == "CANCELLED"
    inputs = forex_inputs()
    for evidence in (inputs["instrument_specs"]["EURUSD"], inputs["marks"]["EURUSD"], inputs["fx_snapshots"][0]):
        evidence["observed_at"] = "2026-12-02T10:31:00Z"
    result = build_portfolio_contract_exposure(
        as_of="2026-12-02T10:31:00Z", account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"], fx_snapshots=inputs["fx_snapshots"],
        order_intent_store_path=orders_db, paper_execution_journal_path=journal_path,
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW", result["reason_codes"]
    assert result["pending_order_count"] == 0
    assert result["filled_paper_order_count"] == 0


def test_broker_pending_order_is_included_in_currency_exposure():
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs={
            "XAUUSD": {
                "calculation_mode": "LINEAR_CFD", "quote_currency": "USD",
                "contract_size": "100", "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH",
                "snapshot_id": "spec-xauusd", "observed_at": AS_OF,
            }
        },
        marks={"XAUUSD": {
            "price": "2000", "observed_at": AS_OF,
            "source": "closed-market-bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-xauusd",
        }},
        pending_orders_verified_absent=True, open_positions_verified_absent=True,
        broker_pending_orders_snapshot={
            "status": "VALID", "complete": True, "observed_at": AS_OF,
            "source": "broker-pending-orders", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "pending-orders-1",
            "orders_count": 1, "orders": [{
                "order_id": "broker-order-1", "instrument": "XAUUSD", "side": "BUY",
                "remaining_quantity": "0.1", "observed_at": AS_OF,
                "source": "broker-pending-orders", "snapshot_id": "pending-order-row-1",
            }],
        },
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert result["broker_pending_order_count"] == 1
    assert Decimal(result["native_exposure_by_currency"]["USD"]["pending_net"]) == Decimal("20000.0")


def test_broker_pending_snapshot_staleness_blocks():
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs={
            "XAUUSD": {
                "calculation_mode": "LINEAR_CFD", "quote_currency": "USD",
                "contract_size": "100", "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH",
                "snapshot_id": "spec-xauusd", "observed_at": AS_OF,
            }
        },
        marks={"XAUUSD": {
            "price": "2000", "observed_at": AS_OF,
            "source": "closed-market-bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-xauusd",
        }},
        pending_orders_verified_absent=True,
        open_positions_verified_absent=True,
        broker_pending_orders_snapshot={
            "status": "VALID", "complete": True, "observed_at": "2026-12-02T09:00:00Z",
            "source": "broker-pending-orders", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "pending-orders-stale",
            "orders_count": 0, "orders": [],
        },
        max_market_data_age_seconds=60,
    )
    assert result["status"] == "BLOCKED"
    assert "BROKER_PENDING_ORDER_SNAPSHOT_INVALID_OR_INCOMPLETE" in result["reason_codes"]



def test_positions_missing_snapshot_or_explicit_absence_blocks():
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"],
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert "OPEN_POSITION_STATE_NOT_PROVIDED_OR_VERIFIED_ABSENT" in result["reason_codes"]


def test_incomplete_open_position_snapshot_blocks_even_when_empty():
    inputs = forex_inputs()
    snapshot = position_snapshot([])
    snapshot["coverage"] = "PARTIAL"
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], open_positions_snapshot=snapshot,
        pending_orders_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert "OPEN_POSITION_SNAPSHOT_INVALID_OR_INCOMPLETE" in result["reason_codes"]


def test_unsupported_contract_calculation_mode_blocks():
    inputs = forex_inputs()
    inputs["instrument_specs"]["EURUSD"]["calculation_mode"] = "INVERSE_CFD"
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], open_positions_verified_absent=True,
        pending_orders_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("INSTRUMENT_CONTRACT_SPEC_INVALID" in reason for reason in result["reason_codes"])



def test_paper_queued_with_durable_acceptance_event_is_cross_store_inconsistent(tmp_path):
    orders_db, _ = queued_intent(tmp_path)
    journal_path = tmp_path / "paper-execution.sqlite"
    journal = PaperExecutionJournal(journal_path)
    journal.append(
        intent_id="paper-eurusd-1", bar_id="bar-acceptance",
        event_type="ORDER_ACCEPTED", event_at=AS_OF,
        payload={"bar_fingerprint": "test", "instrument": "EURUSD"},
    )
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], order_intent_store_path=orders_db,
        paper_execution_journal_path=journal_path, open_positions_verified_absent=True,
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("PAPER_QUEUED_HAS_EXECUTION_JOURNAL_EVENTS" in x for x in result["reason_codes"])



def test_review_only_intents_do_not_require_paper_execution_journal(tmp_path):
    store = OrderIntentEventStore(tmp_path / "orders-review.sqlite")
    intent = create_intent(
        intent_id="review-only-1", instrument="EURUSD", side="BUY",
        created_at="2026-12-02T09:00:00Z", decision_id="decision-1",
        scenario_id="scenario-1", order_type="MARKET_REVIEW", quantity="1",
    )
    store.initialize(intent)
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"],
        order_intent_store_path=tmp_path / "orders-review.sqlite",
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert result["evidence_coverage"]["paper_orders"] == "ORDER_INTENT_STORE_ONLY"


def test_paper_open_without_execution_acceptance_event_blocks(tmp_path):
    orders_db, store = queued_intent(tmp_path)
    current = store.get("paper-eurusd-1")
    store.transition(
        "paper-eurusd-1", to_status="PAPER_OPEN", at="2026-12-02T09:03:00Z",
        reason="test lifecycle transition without execution journal",
        expected_version=current["version"],
    )
    journal_path = tmp_path / "paper-execution.sqlite"
    PaperExecutionJournal(journal_path)
    inputs = forex_inputs()
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], order_intent_store_path=orders_db,
        paper_execution_journal_path=journal_path,
        open_positions_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("PAPER_STATE_WITHOUT_DURABLE_ACCEPTANCE" in x for x in result["reason_codes"])



def test_explicitly_empty_portfolio_returns_zero_with_full_coverage():
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs={}, marks={}, fx_snapshots=[],
        open_positions_verified_absent=True,
        pending_orders_verified_absent=True,
        broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "PASS_FOR_REVIEW"
    assert result["record_count"] == 0
    assert result["native_exposure_by_currency"] == {}
    assert result["account_currency_equivalent"]["combined_net"] == "0"
    assert result["account_currency_equivalent"]["combined_gross"] == "0"
    assert result["evidence_coverage"] == {
        "open_positions": "EXPLICIT_VERIFIED_ABSENCE",
        "paper_orders": "EXPLICIT_VERIFIED_ABSENCE",
        "broker_pending_orders": "EXPLICIT_VERIFIED_ABSENCE",
    }


def test_broker_order_snapshot_count_mismatch_blocks():
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs={
            "XAUUSD": {
                "calculation_mode": "LINEAR_CFD", "quote_currency": "USD",
                "contract_size": "100", "source": "broker-symbol-metadata",
                "quality_status": "VALID", "freshness_status": "FRESH",
                "snapshot_id": "spec-xauusd", "observed_at": AS_OF,
            }
        },
        marks={"XAUUSD": {
            "price": "2000", "observed_at": AS_OF,
            "source": "closed-market-bar", "quality_status": "VALID",
            "freshness_status": "FRESH", "snapshot_id": "mark-xauusd",
        }},
        open_positions_verified_absent=True, pending_orders_verified_absent=True,
        broker_pending_orders_snapshot={
            "status": "VALID", "quality_status": "VALID", "freshness_status": "FRESH",
            "complete": True, "observed_at": AS_OF, "source": "broker-pending-orders",
            "snapshot_id": "pending-orders-count-mismatch", "orders_count": 1, "orders": [],
        },
    )
    assert result["status"] == "BLOCKED"
    assert "BROKER_PENDING_ORDER_SNAPSHOT_INVALID_OR_INCOMPLETE" in result["reason_codes"]


def test_contract_and_mark_must_state_quality_and_freshness_explicitly():
    inputs = forex_inputs()
    inputs["instrument_specs"]["EURUSD"].pop("quality_status")
    inputs["marks"]["EURUSD"].pop("freshness_status")
    result = build_portfolio_contract_exposure(
        as_of=AS_OF, account_currency="USD",
        instrument_specs=inputs["instrument_specs"], marks=inputs["marks"],
        fx_snapshots=inputs["fx_snapshots"], open_positions_verified_absent=True,
        pending_orders_verified_absent=True, broker_pending_orders_verified_absent=True,
    )
    assert result["status"] == "BLOCKED"
    assert any("INSTRUMENT_CONTRACT_SPEC_NOT_VALID_AND_FRESH" in x for x in result["reason_codes"])
    assert any("MARKET_MARK_NOT_VALID_AND_FRESH" in x for x in result["reason_codes"])
