import pandas as pd
import pytest

from market_intelligence.dataset_assembly import assemble_ohlc_chunks, DatasetAssemblyError


def frame(times, source="TEST"):
    return pd.DataFrame({
        "time": pd.to_datetime(times, utc=True), "open": [100.] * len(times),
        "high": [102.] * len(times), "low": [99.] * len(times),
        "close": [101.] * len(times), "tick_volume": [2] * len(times),
        "symbol": ["XAUUSD"] * len(times), "timeframe": ["M15"] * len(times),
        "source": [source] * len(times),
    })


def test_chunks_assemble_sorted_and_fingerprinted():
    first=frame(["2026-01-01T00:15:00Z"])
    second=frame(["2026-01-01T00:00:00Z"])
    result, manifest=assemble_ohlc_chunks([first,second],symbol="XAUUSD",timeframe="M15")
    assert result.time.is_monotonic_increasing
    assert manifest["rows"] == 2
    assert len(manifest["fingerprint_sha256"]) == 64


def test_duplicate_overlap_rejected():
    data=frame(["2026-01-01T00:00:00Z"])
    with pytest.raises(DatasetAssemblyError,match="duplicate timestamps"):
        assemble_ohlc_chunks([data,data],symbol="XAUUSD",timeframe="M15")


def test_chunk_symbol_mismatch_rejected():
    data=frame(["2026-01-01T00:00:00Z"])
    data.loc[0,"symbol"]="US100"
    with pytest.raises(DatasetAssemblyError,match="instrument/timeframe mismatch"):
        assemble_ohlc_chunks([data],symbol="XAUUSD",timeframe="M15")
