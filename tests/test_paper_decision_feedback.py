import hashlib
import json

from market_intelligence.paper_decision_feedback import build_paper_decision_feedback


def _seal(packet,field):
    body=dict(packet);body.pop(field,None)
    packet[field]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return packet


def _performance():
    return _seal({"status":"REPORT_READY","as_of":"2026-12-02T10:00:00Z","closed_trades":[
        {"intent_id":"i1","decision_id":"d1","scenario_id":"s1","instrument":"XAUUSD","side":"BUY",
         "closed_at":"2026-12-02T09:30:00Z","net_realized_pnl_native":"12","pnl_unit":"native_price_times_quantity",
         "lifecycle_status":"PAPER_CLOSED"}]},"report_hash")


def test_paper_outcome_links_by_decision_and_scenario_and_merges_verified_valuation():
    report=_performance()
    decisions=[{"decision_id":"d1","decision_at":"2026-12-02T09:00:00Z","instrument":"XAUUSD",
        "decision_type":"TRADE_CANDIDATE","scenario_refs":[{"scenario_id":"s1","status":"SELECTED_CONDITIONAL"}]}]
    valuation=_seal({"status":"AVAILABLE","source_report_hash":report["report_hash"],"trade_results":[
        {"intent_id":"i1","decision_id":"d1","scenario_id":"s1","status":"AVAILABLE","net_realized_pnl_account_currency":"10",
         "pnl_currency":"USD","r_status":"AVAILABLE","net_realized_r_multiple":"0.5","reason_codes":[]}]},"valuation_hash")
    result=build_paper_decision_feedback(decisions=decisions,paper_performance=report,as_of="2026-12-02T10:00:00Z",paper_valuation=valuation)
    assert result["status"]=="AVAILABLE" and result["linked_trade_count"]==1
    row=result["linked_trades"][0]
    assert row["decision_id"]=="d1" and row["scenario_id"]=="s1"
    assert row["native_pnl_unit"]=="native_price_times_quantity"
    assert row["pnl_account_currency"]=="10" and row["net_realized_r_multiple"]=="0.5"
    assert result["learning_enabled"] is False and result["execution_authorized"] is False


def test_paper_outcome_unlinked_on_scenario_or_instrument_conflict():
    result=build_paper_decision_feedback(decisions=[{"decision_id":"d1","decision_at":"2026-12-02T09:00:00Z",
        "instrument":"EURUSD","scenario_refs":[]}],paper_performance=_performance(),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="AVAILABLE_WITH_ISSUES"
    assert result["unlinked_trades"][0]["reason"]=="INSTRUMENT_MISMATCH"
    assert result["linked_trades"]==[]


def test_paper_outcome_requires_exact_scenario_id():
    report=_performance();report["closed_trades"][0].pop("scenario_id");_seal(report,"report_hash")
    result=build_paper_decision_feedback(decisions=[{"decision_id":"d1","decision_at":"2026-12-02T09:00:00Z",
        "instrument":"XAUUSD","scenario_refs":[{"scenario_id":"s1"}]}],paper_performance=report,as_of="2026-12-02T10:00:00Z")
    assert result["linked_trades"]==[]
    assert result["unlinked_trades"][0]["reason"]=="SCENARIO_ID_MISSING"


def test_paper_feedback_rejects_tampered_performance_hash():
    report=_performance();report["closed_trades"][0]["net_realized_pnl_native"]="999"
    result=build_paper_decision_feedback(decisions=[],paper_performance=report,as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="BLOCKED" and result["reason"]=="PAPER_PERFORMANCE_HASH_INVALID"


def test_paper_feedback_does_not_double_count_duplicate_intents():
    report=_performance();report["closed_trades"].append(dict(report["closed_trades"][0]));_seal(report,"report_hash")
    result=build_paper_decision_feedback(decisions=[],paper_performance=report,as_of="2026-12-02T10:00:00Z")
    assert result["linked_trades"]==[] and result["unlinked_trade_count"]==2
    assert {row["reason"] for row in result["unlinked_trades"]}=={"PAPER_INTENT_ID_DUPLICATE"}


def test_paper_feedback_does_not_link_post_cutoff_trade():
    report=_performance();report["closed_trades"][0]["closed_at"]="2026-12-02T10:01:00Z";_seal(report,"report_hash")
    result=build_paper_decision_feedback(decisions=[],paper_performance=report,as_of="2026-12-02T10:00:00Z")
    assert result["linked_trade_count"]==0 and result["unlinked_trade_count"]==0


def test_paper_feedback_analytics_keep_native_currencies_and_incomplete_r_separate():
    report=_performance();trade=dict(report["closed_trades"][0]);trade.update({"intent_id":"i2","decision_id":"d2","scenario_id":"s2",
        "net_realized_pnl_native":"5","closed_at":"2026-12-02T09:45:00Z"});report["closed_trades"].append(trade);_seal(report,"report_hash")
    decisions=[{"decision_id":"d1","decision_at":"2026-12-02T09:00:00Z","instrument":"XAUUSD","decision_type":"TRADE_CANDIDATE","scenario_refs":[{"scenario_id":"s1"}]},
        {"decision_id":"d2","decision_at":"2026-12-02T09:10:00Z","instrument":"XAUUSD","decision_type":"TRADE_CANDIDATE","scenario_refs":[{"scenario_id":"s2"}]}]
    valuation=_seal({"status":"AVAILABLE","source_report_hash":report["report_hash"],"trade_results":[
        {"intent_id":"i1","status":"AVAILABLE","net_realized_pnl_account_currency":"10","pnl_currency":"USD","r_status":"AVAILABLE","net_realized_r_multiple":"0.5"},
        {"intent_id":"i2","status":"AVAILABLE","net_realized_pnl_account_currency":"7","pnl_currency":"EUR","r_status":"BLOCKED","net_realized_r_multiple":None}]},"valuation_hash")
    result=build_paper_decision_feedback(decisions=decisions,paper_performance=report,as_of="2026-12-02T10:00:00Z",paper_valuation=valuation)
    summary=result["analytics_by_instrument"][0]
    assert summary["linked_trade_count"]==2
    assert {row["currency"] for row in summary["account_currency_groups"]}=={"USD","EUR"}
    assert summary["r_summary"]=={"status":"INCOMPLETE","trade_count":1,"unvalued_trade_count":1,"mean_r":None}


def test_shadow_runner_passes_explicit_paper_valuation_input(tmp_path,monkeypatch,capsys):
    from market_intelligence import runtime_shadow_runner_cli
    valuation={"account_currency":"USD","instrument_specs":{},"fx_snapshots":[]}
    source=tmp_path/"valuation.json";source.write_text(json.dumps(valuation),encoding="utf-8")
    captured={}
    def fake_cycle(**kwargs):
        captured.update(kwargs)
        return {"status":"BLOCKED","instrument":"XAUUSD","as_of":"2026-12-02T10:00:00Z",
            "cycle_gate_summary":{},"local_reasoner_result":{},"packet_hash":"fixture"}
    monkeypatch.setattr(runtime_shadow_runner_cli,"run_runtime_shadow_cycle",fake_cycle)
    assert runtime_shadow_runner_cli.main(["--symbol","XAUUSD","--as-of","2026-12-02T10:00:00Z",
        "--paper-valuation-input-json",str(source),"--output",str(tmp_path/"packet.json")])==2
    capsys.readouterr()
    assert captured["paper_valuation_input"]==valuation
