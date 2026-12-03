import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from market_intelligence import cli
from market_intelligence.cli import build_parser
from market_intelligence.runtime_multi_asset_bridge import build_runtime_return_evidence

def test_runtime_shadow_batch_parser_wires_command():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","XAUUSD,NAS100"])
    assert args.func.__name__=="cmd_multi_symbol_shadow_batch"
    assert args.timeframes=="M15,H1,H4,D1"
    assert args.cross_asset_timeframe=="H1"
    assert args.min_correlation_observations==30
    assert args.invoke_local_model is False


def test_runtime_shadow_batch_accepts_cross_asset_review_controls():
    args=build_parser().parse_args([
        "runtime-shadow-batch","--symbols","EURUSD,GBPUSD",
        "--cross-asset-timeframe","H4","--min-correlation-observations","48",
    ])
    assert args.cross_asset_timeframe=="H4"
    assert args.min_correlation_observations==48


def test_runtime_shadow_batch_checkpoint_resume_controls():
    args=build_parser().parse_args([
        "runtime-shadow-batch","--symbols","EURUSD","--as-of","2026-12-02T10:00:00Z",
        "--checkpoint","state.json","--resume",
    ])
    assert args.checkpoint=="state.json"
    assert args.resume is True


def test_runtime_shadow_batch_accepts_portfolio_risk_input():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD",
        "--portfolio-risk-input-json","portfolio.json"])
    assert args.portfolio_risk_input_json=="portfolio.json"


def test_runtime_shadow_batch_accepts_incident_ledger():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD",
        "--incident-ledger","state/incidents"])
    assert args.incident_ledger=="state/incidents"


def test_batch_cli_handles_empty_risk_valid_candidate_universe(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli,"settings",SimpleNamespace(
        ensure_directories=lambda:None,data_dir=tmp_path,market_data_dir=tmp_path/"market"))
    from market_intelligence import runtime_shadow_cycle
    monkeypatch.setattr(runtime_shadow_cycle,"run_runtime_shadow_cycle",lambda *,symbol,as_of,**kwargs:{
        "instrument":symbol,"as_of":as_of,"status":"BLOCKED",
        "market_decision_assessment":{"classification":"DEFER"},
    })
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","XAUUSD",
        "--timeframes","M15","--as-of","2026-12-03T10:00:00Z",
        "--checkpoint",str(tmp_path/"checkpoint.json"),"--output",str(tmp_path/"reports")])

    assert args.func(args)==0
    report=json.loads(capsys.readouterr().out)
    assert report["cross_asset_review_status"]=="INSUFFICIENT_CANDIDATE_UNIVERSE"
    assert report["portfolio_risk_admission_status"]=="NOT_EVALUATED_INSUFFICIENT_CANDIDATES"
    assert report["live_trading_enabled"] is False


def test_runtime_incidents_verify_command_is_registered():
    args=build_parser().parse_args(["runtime-incidents","verify","--ledger-dir","state/incidents"])
    assert args.func.__name__=="cmd_runtime_incidents"
    assert args.operation=="verify"


def test_portfolio_risk_json_loader_rejects_duplicate_keys_and_resolves_local_paths(tmp_path):
    duplicate=tmp_path/"duplicate.json"
    duplicate.write_text('{"as_of":"2026-12-02T10:00:00Z","as_of":"2026-12-02T11:00:00Z"}',encoding="utf-8")
    import pytest
    with pytest.raises(ValueError,match="duplicate JSON key"):
        cli._load_portfolio_risk_review_inputs(duplicate)
    contract_path=tmp_path/"contract.json"
    contract_path.write_text(json.dumps({"portfolio_contract_inputs":{
        "order_intent_store_path":"state/orders.db","paper_execution_journal_path":"state/paper.db"}}),encoding="utf-8")
    loaded=cli._load_portfolio_risk_review_inputs(contract_path)
    contract=loaded["portfolio_contract_inputs"]
    assert contract["order_intent_store_path"]==str((tmp_path/"state"/"orders.db").resolve())
    assert contract["paper_execution_journal_path"]==str((tmp_path/"state"/"paper.db").resolve())


def test_runtime_shadow_batch_cli_runs_and_resumes_checkpoint_end_to_end(tmp_path, monkeypatch, capsys):
    cutoff="2026-12-02T10:00:00Z"
    start=datetime(2026,12,2,10,tzinfo=timezone.utc)-timedelta(hours=39)
    frames={"H1":[{"time":(start+timedelta(hours=i)).isoformat(),"close":str(100+i+(i%3))} for i in range(40)]}
    packets={}
    for symbol in ("EURUSD","GBPUSD"):
        packets[symbol]={
            "instrument":symbol,"as_of":cutoff,
            "cross_asset_return_evidence":build_runtime_return_evidence(frames=frames,as_of=cutoff),
            "market_decision_assessment":{"classification":"TRADE_CANDIDATE"},
            "risk_review":{"status":"PASS_FOR_SHADOW_REVIEW","risk_review":{"sizing":{
                "estimated_loss_at_candidate":"10","account_currency":"USD","account_snapshot_id":"account-snapshot-1",
                "policy_account_scope":"broker/server/account-1"}}},
            "opportunity_assessment":{"instrument":symbol,"as_of":cutoff,"opportunities":[{
                "opportunity_id":"OP-"+symbol,"scenario_id":"SC-"+symbol,"instrument":symbol,
                "classification":"ACCEPTABLE","score":80,"blockers":[],"conflicts":[],
            }]},
        }
    monkeypatch.setattr(cli,"settings",SimpleNamespace(
        ensure_directories=lambda:None,data_dir=tmp_path,market_data_dir=tmp_path/"market"))
    from market_intelligence import runtime_shadow_cycle
    cycle_kwargs={}
    def fake_cycle(*,symbol,**kwargs):
        cycle_kwargs[symbol]=kwargs
        return packets[symbol]
    monkeypatch.setattr(runtime_shadow_cycle,"run_runtime_shadow_cycle",fake_cycle)
    risk_common={"as_of":cutoff,"portfolio_snapshot_id":"account-snapshot-1",
        "account_scope":"broker/server/account-1","source":"validated-account-snapshot",
        "observed_at":cutoff,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,
        "proposed_risk":10,"max_risk_fraction":0.02,"max_total_risk_fraction":0.03}
    portfolio_input=tmp_path/"portfolio-risk.json"
    portfolio_input.write_text(json.dumps({"schema_version":"runtime-portfolio-risk-review-input/0.1.0",
        "as_of":cutoff,"portfolio_snapshot_id":"account-snapshot-1",
        "account_scope":"broker/server/account-1","account_currency":"USD",
        "risk_inputs":{"EURUSD":risk_common,"GBPUSD":risk_common}}),encoding="utf-8")
    common=["runtime-shadow-batch","--symbols","EURUSD,GBPUSD","--as-of",cutoff,
        "--checkpoint",str(tmp_path/"checkpoint.json"),"--output",str(tmp_path/"reports"),
        "--incident-ledger",str(tmp_path/"incidents")]
    common.extend(["--portfolio-risk-input-json",str(portfolio_input)])
    common.extend(["--invoke-local-model","--local-model","qwen3:8b"])
    args=build_parser().parse_args(common)
    assert args.func(args)==0
    first=json.loads(capsys.readouterr().out)
    assert first["cross_asset_review_status"]=="AVAILABLE"
    assert first["cross_asset_candidates"]==2
    assert first["portfolio_risk_admission_status"]=="REVIEW_ONLY"
    assert first["incident_summary"]["status"]=="NO_TRANSITIONS"
    assert cycle_kwargs["EURUSD"]["invoke_local_model"] is True
    assert cycle_kwargs["EURUSD"]["local_model"]=="qwen3:8b"
    assert cycle_kwargs["EURUSD"]["local_reasoner_endpoint"]=="http://127.0.0.1:11434/api/generate"
    monkeypatch.setattr(runtime_shadow_cycle,"run_runtime_shadow_cycle",lambda **kwargs:(_ for _ in ()).throw(AssertionError("completed cycles must be reused")))
    args=build_parser().parse_args(common+["--resume"])
    assert args.func(args)==0
    second=json.loads(capsys.readouterr().out)
    assert second["batch_hash"]==first["batch_hash"]


def test_runtime_shadow_batch_preflight_flag():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD","--preflight-only"])
    assert args.preflight_only is True
