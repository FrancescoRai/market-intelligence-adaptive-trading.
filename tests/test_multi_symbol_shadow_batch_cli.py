from market_intelligence.cli import build_parser

def test_runtime_shadow_batch_parser_wires_command():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","XAUUSD,NAS100"])
    assert args.func.__name__=="cmd_multi_symbol_shadow_batch"
    assert args.timeframes=="M15,H1,H4,D1"


def test_runtime_shadow_batch_preflight_flag():
    args=build_parser().parse_args(["runtime-shadow-batch","--symbols","EURUSD","--preflight-only"])
    assert args.preflight_only is True
