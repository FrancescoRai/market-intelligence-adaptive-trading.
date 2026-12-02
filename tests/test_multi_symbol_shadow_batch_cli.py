from market_intelligence.cli import build_parser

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


def test_runtime_shadow_batch_preflight_flag():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD","--preflight-only"])
    assert args.preflight_only is True
