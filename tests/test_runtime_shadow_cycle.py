from market_intelligence.runtime_shadow_cycle import run_runtime_shadow_cycle
def test_cycle_missing_partitions_fails_closed(tmp_path):
 try:run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15",),market_data_root=tmp_path)
 except FileNotFoundError:pass
 else:raise AssertionError("missing data must fail closed")


def test_cycle_rejects_naive_cutoff_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15",),as_of="2026-11-27T12:00:00",market_data_root=tmp_path)
    except ValueError as exc:
        assert "timezone-aware" in str(exc)
    else:
        raise AssertionError("naive cutoff must be rejected")


def test_cycle_rejects_duplicate_timeframes_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="EURUSD",timeframes=("M15","M15"),market_data_root=tmp_path)
    except ValueError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate timeframe must be rejected")


def test_cycle_rejects_empty_symbol_before_data_access(tmp_path):
    try:
        run_runtime_shadow_cycle(symbol="",timeframes=("M15",),market_data_root=tmp_path)
    except ValueError as exc:
        assert "symbol" in str(exc)
    else:
        raise AssertionError("empty symbol must be rejected")
