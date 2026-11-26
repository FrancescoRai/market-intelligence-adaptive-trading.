from market_intelligence.cli import build_parser


def test_lifecycle_controller_cli_parser():
    args=build_parser().parse_args(["run-forecast-lifecycle-controller","--jobs","jobs.json","--resume"])
    assert args.jobs=="jobs.json"
    assert args.resume is True
    assert args.func.__name__=="cmd_run_forecast_lifecycle_controller"
