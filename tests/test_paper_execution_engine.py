import sqlite3
from decimal import Decimal
import pytest
from market_intelligence.offline_order_intent import create_intent
from market_intelligence.order_intent_store import OrderIntentEventStore
from market_intelligence.paper_execution_engine import PaperExecutionEngine, PaperExecutionError, PaperExecutionJournal, PaperExecutionPolicy

def queued_order(tmp_path, *, order_type="MARKET_REVIEW", quantity="1", side="BUY",
                 limit_price=None, stop_price=None, created_at="2026-12-01T09:00:00Z",
                 queued_at="2026-12-01T09:02:00Z", expiry=None, intent_id="paper-1", target_price=None, metadata=None):
    store = OrderIntentEventStore(tmp_path / "orders.sqlite")
    intent = create_intent(intent_id=intent_id, instrument="XAUUSD", side=side,
        created_at=created_at, decision_id="decision-1", scenario_id="scenario-1",
        order_type=order_type, quantity=quantity, limit_price=limit_price,
        stop_price=stop_price, target_price=target_price, expiry=expiry, metadata=metadata)
    store.initialize(intent)
    current = store.transition(intent_id, to_status="REVIEWED", at="2026-12-01T09:01:00Z",
        reason="operator reviewed", expected_version=1)
    store.transition(intent_id, to_status="PAPER_QUEUED", at=queued_at,
        reason="paper simulation requested", expected_version=current["version"])
    return store

def bar(*, open_time="2026-12-01T10:00:00Z", close_time="2026-12-01T10:15:00Z",
        opened="100", high="101", low="99", close="100.5", capacity="10", bar_id="bar-1"):
    return {"instrument":"XAUUSD","timeframe":"M15","source":"fixture",
        "available_quantity_source":"explicit-test-capacity","bar_id":bar_id,
        "open_time":open_time,"close_time":close_time,"open":opened,"high":high,
        "low":low,"close":close,"available_quantity":capacity}

def engine(tmp_path, store, **policy):
    return PaperExecutionEngine(order_store=store,journal_path=tmp_path/"execution.sqlite",
        policy=PaperExecutionPolicy(**policy))

def test_market_fill_costs_and_replay_are_idempotent(tmp_path):
    store=queued_order(tmp_path)
    sim=engine(tmp_path,store,spread="0.2",slippage_bps="10",commission_per_unit="0.02")
    result=sim.process_bar(bar())
    assert result["fill_count"]==1
    fill=result["fills"][0]
    assert Decimal(fill["reference_price"])==Decimal("100")
    assert Decimal(fill["execution_price"])==Decimal("100.2")
    assert Decimal(fill["spread_cost"])==Decimal("0.1")
    assert Decimal(fill["slippage_cost"])==Decimal("0.1")
    assert Decimal(fill["commission"])==Decimal("0.02")
    assert store.get("paper-1")["status"]=="PAPER_FILLED"
    replay=sim.process_bar(bar())
    assert replay["fill_count"]==0 and replay["idempotent_skip_count"]==1
    assert len(PaperExecutionJournal(tmp_path/"execution.sqlite").events_for("paper-1"))==2

def test_partial_fill_completes_across_bars_without_overfilling(tmp_path):
    store=queued_order(tmp_path); sim=engine(tmp_path,store)
    first=sim.process_bar(bar(capacity="0.4"))
    assert Decimal(first["filled_quantity"])==Decimal("0.4")
    assert store.get("paper-1")["status"]=="PAPER_PARTIAL"
    second=sim.process_bar(bar(open_time="2026-12-01T10:15:00Z",
        close_time="2026-12-01T10:30:00Z",capacity="0.6",bar_id="bar-2"))
    assert Decimal(second["filled_quantity"])==Decimal("0.6")
    assert store.get("paper-1")["status"]=="PAPER_FILLED"
    fills=[e for e in PaperExecutionJournal(tmp_path/"execution.sqlite").events_for("paper-1")
        if e["event_type"]=="ENTRY_FILL"]
    assert sum(Decimal(e["payload"]["quantity"]) for e in fills)==Decimal("1")

def test_protective_target_closes_position_and_records_net_pnl(tmp_path):
    store=queued_order(tmp_path, target_price="101", metadata={"protective_stop_price":"99"})
    sim=engine(tmp_path,store)
    sim.process_bar(bar())
    result=sim.process_bar(bar(open_time="2026-12-01T10:15:00Z",close_time="2026-12-01T10:30:00Z",
        opened="100.5",low="100",high="102",close="101.5",bar_id="bar-2"))
    assert len(result["exit_fills"]) == 1
    exit_fill=result["exit_fills"][0]
    assert exit_fill["reason"] == "TARGET_TOUCHED"
    assert Decimal(exit_fill["net_realized_pnl"]) == Decimal("1")
    assert store.get("paper-1")["status"] == "PAPER_CLOSED"
    events=PaperExecutionJournal(tmp_path/"execution.sqlite").events_for("paper-1")
    assert [event["event_type"] for event in events].count("EXIT_FILL") == 1

def test_stop_and_target_same_bar_defer_exit_for_unknown_intrabar_path(tmp_path):
    store=queued_order(tmp_path, target_price="101", metadata={"protective_stop_price":"99"})
    sim=engine(tmp_path,store)
    sim.process_bar(bar())
    result=sim.process_bar(bar(open_time="2026-12-01T10:15:00Z",close_time="2026-12-01T10:30:00Z",
        opened="100",low="98",high="102",close="100",bar_id="bar-2"))
    assert result["exit_fills"][0]["reason"] == "STOP_TARGET_INTRABAR_PATH_UNKNOWN"
    assert store.get("paper-1")["status"] == "PAPER_FILLED"

def test_target_exit_partially_closes_position_across_bars(tmp_path):
    store=queued_order(tmp_path, quantity="1", target_price="101")
    sim=engine(tmp_path,store)
    sim.process_bar(bar())
    first=sim.process_bar(bar(open_time="2026-12-01T10:15:00Z",close_time="2026-12-01T10:30:00Z",
        opened="100.5",low="100",high="102",close="101.5",capacity="0.4",bar_id="bar-2"))
    assert Decimal(first["exit_fills"][0]["quantity"]) == Decimal("0.4")
    assert store.get("paper-1")["status"] == "PAPER_FILLED"
    second=sim.process_bar(bar(open_time="2026-12-01T10:30:00Z",close_time="2026-12-01T10:45:00Z",
        opened="101.2",low="101",high="101.4",close="101.1",capacity="0.6",bar_id="bar-3"))
    assert Decimal(second["exit_fills"][0]["quantity"]) == Decimal("0.6")
    assert store.get("paper-1")["status"] == "PAPER_CLOSED"

def test_exit_journal_recovers_interrupted_closed_transition(tmp_path):
    store=queued_order(tmp_path, target_price="101")
    sim=engine(tmp_path,store)
    sim.process_bar(bar())
    exit_bar=bar(open_time="2026-12-01T10:15:00Z",close_time="2026-12-01T10:30:00Z",
        opened="100.5",low="100",high="102",close="101.5",bar_id="bar-2")
    original=store.transition
    def interrupt(intent_id, *, to_status, **kwargs):
        if to_status == "PAPER_CLOSED": raise RuntimeError("simulated crash after exit append")
        return original(intent_id,to_status=to_status,**kwargs)
    store.transition=interrupt
    with pytest.raises(RuntimeError): sim.process_bar(exit_bar)
    store.transition=original
    sim.process_bar(exit_bar)
    events=PaperExecutionJournal(tmp_path/"execution.sqlite").events_for("paper-1")
    assert sum(event["event_type"] == "EXIT_FILL" for event in events) == 1
    assert store.get("paper-1")["status"] == "PAPER_CLOSED"

def test_full_exit_of_partial_entry_cancels_unfilled_order_residual(tmp_path):
    store=queued_order(tmp_path, quantity="1", target_price="101")
    sim=engine(tmp_path,store)
    sim.process_bar(bar(capacity="0.4"))
    assert store.get("paper-1")["status"] == "PAPER_PARTIAL"
    sim.process_bar(bar(open_time="2026-12-01T10:15:00Z",close_time="2026-12-01T10:30:00Z",
        opened="100.5",low="100",high="102",close="101.5",capacity="0.4",bar_id="bar-2"))
    assert store.get("paper-1")["status"] == "CANCELLED"
    later=sim.process_bar(bar(open_time="2026-12-01T10:30:00Z",close_time="2026-12-01T10:45:00Z",
        opened="100",low="99",high="101",close="100.5",capacity="10",bar_id="bar-3"))
    assert later["fill_count"] == 0

def test_limit_order_gap_and_touch_logic(tmp_path):
    store=queued_order(tmp_path,order_type="LIMIT_REVIEW",limit_price="99.5")
    result=engine(tmp_path,store).process_bar(bar(opened="100",low="99",high="101"))
    assert result["fill_count"]==1
    assert result["fills"][0]["fill_kind"]=="LIMIT_TOUCH"
    assert Decimal(result["fills"][0]["execution_price"])<=Decimal("99.5")

def test_stop_limit_intrabar_ambiguity_fails_closed(tmp_path):
    store=queued_order(tmp_path,order_type="STOP_LIMIT_REVIEW",stop_price="101",limit_price="101.5")
    result=engine(tmp_path,store).process_bar(bar(opened="100",low="100",high="102"))
    assert result["fill_count"]==0
    assert result["outcomes"][0]["reason"]=="STOP_LIMIT_INTRABAR_PATH_UNKNOWN"

def test_stop_order_gap_is_adversely_priced(tmp_path):
    store=queued_order(tmp_path,order_type="STOP_REVIEW",stop_price="100.5")
    result=engine(tmp_path,store).process_bar(bar(opened="101",low="100",high="102"))
    assert result["fill_count"]==1
    assert result["fills"][0]["fill_kind"]=="STOP_GAP"
    assert Decimal(result["fills"][0]["reference_price"])==Decimal("101")

def test_order_queued_after_bar_open_is_not_visible_to_that_bar(tmp_path):
    store=queued_order(tmp_path,queued_at="2026-12-01T10:01:00Z")
    result=engine(tmp_path,store).process_bar(bar())
    assert result["eligible_order_count"]==0
    assert result["fill_count"]==0
    assert store.get("paper-1")["status"]=="PAPER_QUEUED"

def test_expiry_intersecting_bar_is_resolved_without_fill(tmp_path):
    store=queued_order(tmp_path,expiry="2026-12-01T10:05:00Z")
    result=engine(tmp_path,store).process_bar(bar())
    assert result["expired_count"]==1
    assert store.get("paper-1")["status"]=="EXPIRED"

def test_reused_bar_id_with_different_liquidity_is_rejected(tmp_path):
    store=queued_order(tmp_path); sim=engine(tmp_path,store)
    sim.process_bar(bar(capacity="1"))
    with pytest.raises(PaperExecutionError): sim.process_bar(bar(capacity="2"))

def test_invalid_ohlc_and_implicit_liquidity_are_rejected(tmp_path):
    store=queued_order(tmp_path); sim=engine(tmp_path,store)
    with pytest.raises(PaperExecutionError): sim.process_bar(bar(low="102"))
    missing=bar(); missing.pop("available_quantity")
    with pytest.raises(PaperExecutionError): sim.process_bar(missing)

def test_fill_journal_recovers_lifecycle_after_interrupted_transition(tmp_path):
    store=queued_order(tmp_path); sim=engine(tmp_path,store)
    original=store.transition
    def interrupt(intent_id,*,to_status,**kwargs):
        if to_status=="PAPER_FILLED": raise RuntimeError("simulated crash after journal append")
        return original(intent_id,to_status=to_status,**kwargs)
    store.transition=interrupt
    with pytest.raises(RuntimeError): sim.process_bar(bar())
    store.transition=original
    retry=sim.process_bar(bar())
    assert retry["idempotent_skip_count"]==1
    assert store.get("paper-1")["status"]=="PAPER_FILLED"
    fills=[e for e in PaperExecutionJournal(tmp_path/"execution.sqlite").events_for("paper-1")
        if e["event_type"]=="ENTRY_FILL"]
    assert len(fills)==1

def test_paper_execution_journal_hash_chain_detects_tampering(tmp_path):
    store=queued_order(tmp_path); engine(tmp_path,store).process_bar(bar())
    journal=PaperExecutionJournal(tmp_path/"execution.sqlite")
    assert journal.verify("paper-1")["status"]=="VALID"
    with sqlite3.connect(tmp_path/"execution.sqlite") as connection:
        connection.execute("DROP TRIGGER paper_execution_no_update")
        connection.execute("UPDATE paper_execution_events SET payload='{}' WHERE intent_id='paper-1'")
    assert journal.verify("paper-1")["status"]=="INVALID"


def test_acceptance_journal_recovers_if_order_transition_interrupted(tmp_path):
    store = queued_order(tmp_path)
    sim = engine(tmp_path, store)
    original = store.transition

    def interrupt_acceptance(intent_id, *, to_status, **kwargs):
        if to_status == "PAPER_OPEN":
            raise RuntimeError("simulated crash after acceptance event append")
        return original(intent_id, to_status=to_status, **kwargs)

    store.transition = interrupt_acceptance
    with pytest.raises(RuntimeError):
        sim.process_bar(bar())
    store.transition = original
    retry = sim.process_bar(bar())
    assert retry["fill_count"] == 1
    assert store.get("paper-1")["status"] == "PAPER_FILLED"
    events = PaperExecutionJournal(tmp_path / "execution.sqlite").events_for("paper-1")
    assert [event["event_type"] for event in events].count("ORDER_ACCEPTED") == 1
    assert [event["event_type"] for event in events].count("ENTRY_FILL") == 1


def test_order_open_state_recovers_if_fill_append_was_interrupted(tmp_path):
    store = queued_order(tmp_path)
    sim = engine(tmp_path, store)
    original = sim.journal.append

    def interrupt_fill(**kwargs):
        if kwargs["event_type"] == "ENTRY_FILL":
            raise RuntimeError("simulated crash after PAPER_OPEN transition")
        return original(**kwargs)

    sim.journal.append = interrupt_fill
    with pytest.raises(RuntimeError):
        sim.process_bar(bar())
    sim.journal.append = original
    retry = sim.process_bar(bar())
    assert retry["fill_count"] == 1
    assert store.get("paper-1")["status"] == "PAPER_FILLED"
    events = PaperExecutionJournal(tmp_path / "execution.sqlite").events_for("paper-1")
    assert [event["event_type"] for event in events].count("ORDER_ACCEPTED") == 1
    assert [event["event_type"] for event in events].count("ENTRY_FILL") == 1


def test_acceptance_recovery_on_next_bar_does_not_duplicate_acceptance(tmp_path):
    store = queued_order(tmp_path)
    sim = engine(tmp_path, store)
    original = store.transition

    def interrupt_acceptance(intent_id, *, to_status, **kwargs):
        if to_status == "PAPER_OPEN":
            raise RuntimeError("interrupted acceptance")
        return original(intent_id, to_status=to_status, **kwargs)

    store.transition = interrupt_acceptance
    with pytest.raises(RuntimeError):
        sim.process_bar(bar())
    store.transition = original
    next_bar = bar(
        open_time="2026-12-01T10:15:00Z", close_time="2026-12-01T10:30:00Z",
        bar_id="bar-2",
    )
    result = sim.process_bar(next_bar)
    assert result["fill_count"] == 1
    current = store.get("paper-1")
    assert current["status"] == "PAPER_FILLED"
    opened = next(event for event in current["events"] if event["status"] == "PAPER_OPEN")
    assert opened["event_at"] == "2026-12-01T10:15:00Z"
    events = PaperExecutionJournal(tmp_path / "execution.sqlite").events_for("paper-1")
    assert [event["event_type"] for event in events].count("ORDER_ACCEPTED") == 1
    assert [event["event_type"] for event in events].count("ENTRY_FILL") == 1


def test_replay_blocks_when_paper_cost_policy_changes_mid_intent(tmp_path):
    store = queued_order(tmp_path)
    first = engine(tmp_path, store)
    first.process_bar(bar(capacity="0"))
    second = PaperExecutionEngine(
        order_store=store, journal_path=tmp_path / "execution.sqlite",
        policy=PaperExecutionPolicy(spread="0.2"),
    )
    with pytest.raises(PaperExecutionError):
        second.process_bar(bar(
            open_time="2026-12-01T10:15:00Z", close_time="2026-12-01T10:30:00Z",
            bar_id="bar-2",
        ))
