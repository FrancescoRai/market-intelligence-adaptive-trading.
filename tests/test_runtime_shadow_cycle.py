from market_intelligence.runtime_shadow_cycle import run_runtime_shadow_cycle
def test_cycle_missing_partitions_fails_closed(tmp_path):
 try:run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15",),market_data_root=tmp_path)
 except FileNotFoundError:pass
 else:raise AssertionError("missing data must fail closed")
