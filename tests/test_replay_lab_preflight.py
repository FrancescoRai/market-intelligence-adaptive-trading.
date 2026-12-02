import pandas as pd
import pytest

from market_intelligence.replay_lab import evaluate_replay_batch, ReplayLabError


def _setup():
    return {"setup_id": "preflight", "side": "LONG", "entry": 100, "stop": 95,
            "target": 110, "entry_at": "2026-11-25T10:00:00Z"}


def _frame():
    return pd.DataFrame({
        "time": pd.to_datetime(["2026-11-25T09:45:00Z", "2026-11-25T10:00:00Z"], utc=True),
        "open": [100., 101.], "high": [103., 104.], "low": [99., 100.],
        "close": [102., 103.], "tick_volume": [1, 2],
        "symbol": ["XAUUSD", "XAUUSD"], "timeframe": ["M15", "M15"],
        "source": ["TEST", "TEST"],
    })


def test_replay_lab_preflight_optional_gate_passes():
    result = evaluate_replay_batch(setups=[_setup()], candle_map={"preflight": [
        {"time": "2026-11-25T10:15:00Z", "open": 103., "high": 104.,
         "low": 102., "close": 103.}
    ]},
        preflight_frames={"preflight": _frame()}, preflight_timeframe="M15")
    assert result["schema"] == "replay-lab/0.5"


def test_replay_lab_preflight_blocks_invalid_dataset():
    data = _frame()
    data.loc[0, "high"] = 50
    with pytest.raises(ReplayLabError, match="preflight blocked"):
        evaluate_replay_batch(setups=[_setup()], candle_map={"preflight": []},
            preflight_frames={"preflight": data}, preflight_timeframe="M15")


def test_replay_lab_preflight_requires_timeframe():
    with pytest.raises(ReplayLabError, match="preflight_timeframe"):
        evaluate_replay_batch(setups=[_setup()], candle_map={"preflight": []},
            preflight_frames={"preflight": _frame()})
