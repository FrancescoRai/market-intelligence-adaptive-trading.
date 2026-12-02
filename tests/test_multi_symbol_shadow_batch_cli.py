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
            "risk_review":{"status":"PASS_FOR_SHADOW_REVIEW","risk_review":{"sizing":{"estimated_loss_at_candidate":"10"}}},
            "opportunity_assessment":{"instrument":symbol,"opportunities":[{
                "opportunity_id":"OP-"+symbol,"scenario_id":"SC-"+symbol,"instrument":symbol,
                "classification":"ACCEPTABLE","score":80,"blockers":[],"conflicts":[],
            }]},
        }
    monkeypatch.setattr(cli,"settings",SimpleNamespace(
        ensure_directories=lambda:None,data_dir=tmp_path,market_data_dir=tmp_path/"market"))
    from market_intelligence import runtime_shadow_cycle
    monkeypatch.setattr(runtime_shadow_cycle,"run_runtime_shadow_cycle",lambda *,symbol,**kwargs:packets[symbol])
    common=["runtime-shadow-batch","--symbols","EURUSD,GBPUSD","--as-of",cutoff,
        "--checkpoint",str(tmp_path/"checkpoint.json"),"--output",str(tmp_path/"reports")]
    args=build_parser().parse_args(common)
    assert args.func(args)==0
    first=json.loads(capsys.readouterr().out)
    assert first["cross_asset_review_status"]=="AVAILABLE"
    assert first["cross_asset_candidates"]==2
    monkeypatch.setattr(runtime_shadow_cycle,"run_runtime_shadow_cycle",lambda **kwargs:(_ for _ in ()).throw(AssertionError("completed cycles must be reused")))
    args=build_parser().parse_args(common+["--resume"])
    assert args.func(args)==0
    second=json.loads(capsys.readouterr().out)
    assert second["batch_hash"]==first["batch_hash"]


def test_runtime_shadow_batch_preflight_flag():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD","--preflight-only"])
    assert args.preflight_only is True
