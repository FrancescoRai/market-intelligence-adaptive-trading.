import json
from decimal import Decimal

import pytest

from market_intelligence.offline_order_intent import create_intent
from market_intelligence.order_intent_store import OrderIntentEventStore
from market_intelligence.paper_execution_cli import main
from market_intelligence.paper_execution_engine import PaperExecutionEngine, PaperExecutionJournal
from market_intelligence.paper_execution_performance import PaperPerformanceError, build_paper_execution_performance, load_runtime_paper_performance, value_paper_performance


def _setup(tmp_path, *, close=True, entry_capacity="1", exit_capacity="1", protective_stop=True,
           bridge_nested_metadata=False):
    orders = OrderIntentEventStore(tmp_path / "orders.sqlite")
    intent = create_intent(
        intent_id="perf-1", instrument="XAUUSD", side="BUY", created_at="2026-12-01T09:00:00Z",
        decision_id="decision-1", scenario_id="scenario-1", order_type="MARKET_REVIEW",
        quantity="1", target_price="101", metadata=(
            {"bridge_schema":"review-to-order-intent-bridge/0.1.0",
             "operator_supplied_metadata":{"protective_stop_price":"99"}}
            if protective_stop and bridge_nested_metadata else
            {"protective_stop_price":"99"} if protective_stop else {}),
    )
    orders.initialize(intent)
    reviewed = orders.transition("perf-1", to_status="REVIEWED", at="2026-12-01T09:01:00Z",
                                 reason="operator review", expected_version=1)
    orders.transition("perf-1", to_status="PAPER_QUEUED", at="2026-12-01T09:02:00Z",
                      reason="paper simulation", expected_version=reviewed["version"])
    journal_path = tmp_path / "execution.sqlite"
    engine = PaperExecutionEngine(order_store=orders, journal_path=journal_path)
    entry_bar = {
        "instrument": "XAUUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-test-capacity", "bar_id": "entry-bar",
        "open_time": "2026-12-01T10:00:00Z", "close_time": "2026-12-01T10:15:00Z",
        "open": "100", "high": "100.5", "low": "99.5", "close": "100.2", "available_quantity": entry_capacity,
    }
    exit_bar = {
        "instrument": "XAUUSD", "timeframe": "M15", "source": "fixture",
        "available_quantity_source": "explicit-test-capacity", "bar_id": "exit-bar",
        "open_time": "2026-12-01T10:15:00Z", "close_time": "2026-12-01T10:30:00Z",
        "open": "100.5", "high": "102", "low": "100", "close": "101.5", "available_quantity": exit_capacity,
    }
    engine.process_bar(entry_bar)
    if close:
        engine.process_bar(exit_bar)
    return orders, journal_path


def test_performance_report_reconstructs_closed_position_and_native_metrics(tmp_path):
    orders, journal_path = _setup(tmp_path)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    assert report["status"] == "REPORT_READY"
    assert report["closed_trade_count"] == 1
    group = report["by_instrument_and_side"][0]
    assert group["instrument"] == "XAUUSD"
    assert group["pnl_unit"] == "native_price_times_quantity"
    assert Decimal(group["expectancy_native"]) == Decimal("1")
    assert group["wins"] == 1 and group["losses"] == 0
    assert report["closed_trades"][0]["decision_id"] == "decision-1"
    assert report["closed_trades"][0]["scenario_id"] == "scenario-1"
    assert report["live_trading_enabled"] is False


def test_performance_report_is_point_in_time_and_keeps_unclosed_position_open(tmp_path):
    orders, journal_path = _setup(tmp_path)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:20:00Z",
    )
    assert report["status"] == "NO_CLOSED_TRADES"
    assert report["closed_trade_count"] == 0
    assert report["open_position_count"] == 1
    assert Decimal(report["open_positions"][0]["open_quantity"]) == Decimal("1")


def test_performance_report_blocks_closed_state_without_exit_evidence(tmp_path):
    orders, journal_path = _setup(tmp_path, close=False)
    current = orders.get("perf-1")
    orders.transition("perf-1", to_status="PAPER_CLOSED", at="2026-12-01T10:31:00Z",
                      reason="invalid administrative close", expected_version=current["version"])
    with pytest.raises(PaperPerformanceError, match="inconsistent"):
        build_paper_execution_performance(
            order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:32:00Z",
        )

def test_runtime_paper_performance_is_optional_read_only_and_cutoff_bound(tmp_path):
    assert load_runtime_paper_performance(orders_db=None,journal_db=None,as_of="2026-12-01T11:00:00Z")["status"]=="NOT_CONFIGURED"
    orders,journal_path=_setup(tmp_path)
    report=load_runtime_paper_performance(orders_db=str(orders.path),journal_db=str(journal_path),as_of="2026-12-01T10:31:00Z")
    assert report["status"]=="REPORT_READY" and report["closed_trade_count"]==1
    assert report["read_only"] is True and report["execution_authorized"] is False


def test_performance_report_recognizes_closed_partial_fill_after_residual_cancel(tmp_path):
    orders, journal_path = _setup(tmp_path, entry_capacity="0.4", exit_capacity="0.4")
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    assert orders.get("perf-1")["status"] == "CANCELLED"
    assert report["closed_trade_count"] == 1
    assert report["closed_trades"][0]["lifecycle_status"] == "CANCELLED"
    assert Decimal(report["closed_trades"][0]["entry_quantity"]) == Decimal("0.4")


def test_paper_execution_cli_exposes_read_only_performance_report(tmp_path, capsys):
    _, journal_path = _setup(tmp_path)
    code = main([
        "performance", "--orders-db", str(tmp_path / "orders.sqlite"),
        "--journal-db", str(journal_path), "--as-of", "2026-12-01T10:31:00Z",
    ])
    result = json.loads(capsys.readouterr().out)
    assert code == 0
    assert result["status"] == "REPORT_READY"
    assert result["execution_authorized"] is False


def test_paper_monetary_valuation_uses_explicit_multiplier_and_cutoff_fx(tmp_path):
    orders, journal_path = _setup(tmp_path)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    bundle = {
        "account_currency":"EUR",
        "instrument_specs":{"XAUUSD":{"spec_id":"spec-1","source":"reviewed-fixture",
            "observed_at":"2026-12-01T09:00:00Z","pnl_currency":"USD",
            "pnl_multiplier":"100","quality_status":"VALID"}},
        "fx_snapshots":[{"base_currency":"EUR","quote_currency":"USD","rate":"1.1",
            "observed_at":"2026-12-01T10:14:00Z","source":"reviewed-fixture","snapshot_id":"fx-entry",
            "quality_status":"VALID","freshness_status":"FRESH"},
            {"base_currency":"EUR","quote_currency":"USD","rate":"1.1",
            "observed_at":"2026-12-01T10:29:00Z","source":"reviewed-fixture","snapshot_id":"fx-exit",
            "quality_status":"VALID","freshness_status":"FRESH"}],
    }
    result = value_paper_performance(report, valuation_input=bundle)
    assert result["status"] == "AVAILABLE"
    assert Decimal(result["trade_results"][0]["net_realized_pnl_account_currency"]) == Decimal(100) / Decimal("1.1")
    assert result["by_instrument_and_side"][0]["currency"] == "EUR"
    assert result["r_status"] == "AVAILABLE"
    assert Decimal(result["r_metrics_by_instrument_and_side"][0]["expectancy_r"]) == Decimal("1")
    assert result["execution_authorized"] is False


def test_paper_monetary_valuation_blocks_missing_or_future_fx_without_partial_total(tmp_path):
    orders, journal_path = _setup(tmp_path)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    bundle = {"account_currency":"EUR","instrument_specs":{"XAUUSD":{"spec_id":"spec-1",
        "source":"reviewed-fixture","observed_at":"2026-12-01T09:00:00Z","pnl_currency":"USD",
        "pnl_multiplier":"100","quality_status":"VALID"}},"fx_snapshots":[]}
    result = value_paper_performance(report, valuation_input=bundle)
    assert result["status"] == "BLOCKED"
    assert result["trade_results"][0]["net_realized_pnl_account_currency"] is None
    assert result["by_instrument_and_side"] == []
    assert result["r_status"] == "BLOCKED"


def test_paper_performance_cli_attaches_explicit_monetary_valuation(tmp_path, capsys):
    _, journal_path = _setup(tmp_path)
    bundle = {"account_currency":"USD","instrument_specs":{"XAUUSD":{"spec_id":"spec-1",
        "source":"reviewed-fixture","observed_at":"2026-12-01T09:00:00Z","pnl_currency":"USD",
        "pnl_multiplier":"100","quality_status":"VALID"}},"fx_snapshots":[]}
    input_path = tmp_path / "valuation.json"
    input_path.write_text(json.dumps(bundle), encoding="utf-8")
    code = main(["performance","--orders-db",str(tmp_path / "orders.sqlite"),
        "--journal-db",str(journal_path),"--as-of","2026-12-01T10:31:00Z",
        "--valuation-input-json",str(input_path)])
    result = json.loads(capsys.readouterr().out)
    assert code == 0
    assert result["monetary_valuation"]["status"] == "AVAILABLE"
    assert Decimal(result["monetary_valuation"]["trade_results"][0]["net_realized_pnl_account_currency"]) == Decimal("100")


def test_missing_explicit_protective_stop_withholds_r_but_keeps_monetary_pnl(tmp_path):
    orders, journal_path = _setup(tmp_path, protective_stop=False)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    bundle = {"account_currency":"USD","instrument_specs":{"XAUUSD":{"spec_id":"spec-1",
        "source":"reviewed-fixture","observed_at":"2026-12-01T09:00:00Z","pnl_currency":"USD",
        "pnl_multiplier":"100","quality_status":"VALID"}},"fx_snapshots":[]}
    result = value_paper_performance(report, valuation_input=bundle)
    assert result["status"] == "AVAILABLE"
    assert Decimal(result["trade_results"][0]["net_realized_pnl_account_currency"]) == Decimal("100")
    assert result["r_status"] == "BLOCKED"
    assert result["r_metrics_by_instrument_and_side"][0]["expectancy_r"] is None


def test_bridge_nested_protective_stop_and_decision_lineage_reach_valuation(tmp_path):
    orders, journal_path = _setup(tmp_path, bridge_nested_metadata=True)
    report = build_paper_execution_performance(
        order_store=orders, journal=PaperExecutionJournal(journal_path), as_of="2026-12-01T10:31:00Z",
    )
    bundle = {"account_currency":"USD","instrument_specs":{"XAUUSD":{"spec_id":"spec-1",
        "source":"reviewed-fixture","observed_at":"2026-12-01T09:00:00Z","pnl_currency":"USD",
        "pnl_multiplier":"100","quality_status":"VALID"}},"fx_snapshots":[]}
    valued = value_paper_performance(report, valuation_input=bundle)
    trade = valued["trade_results"][0]
    assert trade["decision_id"] == "decision-1"
    assert trade["scenario_id"] == "scenario-1"
    assert trade["r_status"] == "AVAILABLE"
    assert Decimal(trade["net_realized_r_multiple"]) == Decimal("1")
