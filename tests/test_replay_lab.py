import unittest
from market_intelligence.replay_lab import evaluate_replay_batch, ReplayLabError, _utc_sort_key


class LabTests(unittest.TestCase):
    def test_batch_and_open_exclusion(self):
        setups = [
            {"setup_id": "a", "side": "LONG", "entry": 100, "stop": 95, "target": 110, "entry_at": "2026-11-25T10:00:00Z", "costs_r": ".1"},
            {"setup_id": "b", "side": "SHORT", "entry": 100, "stop": 105, "target": 90, "entry_at": "2026-11-25T10:00:00Z"},
        ]
        candles = {
            "a": [{"time": "2026-11-25T10:01:00Z", "open": 100, "high": 111, "low": 99, "close": 108}],
            "b": [{"time": "2026-11-25T10:01:00Z", "open": 100, "high": 101, "low": 99, "close": 100}],
        }
        r = evaluate_replay_batch(setups=setups, candle_map=candles)
        self.assertEqual(r["closed_count"], 1)
        self.assertEqual(r["open_count"], 1)
        self.assertEqual(r["metrics"]["expectancy_r"], "1.9")
        self.assertEqual(r["schema"], "replay-lab/0.4")

    def test_dataset_fingerprint_reproducible_and_metadata_retained(self):
        setup = {"setup_id": "f", "side": "LONG", "entry": 100, "stop": 95, "target": 110, "entry_at": "2026-11-25T10:00:00Z"}
        candles = {"f": [{"time": "2026-11-25T10:01:00Z", "open": 100, "high": 101, "low": 99, "close": 100}]}
        meta = {"source": "fixture", "coverage": "declared"}
        first = evaluate_replay_batch(setups=[setup], candle_map=candles, dataset_metadata=meta)
        second = evaluate_replay_batch(setups=[setup], candle_map=candles, dataset_metadata=meta)
        self.assertEqual(first["dataset_fingerprint"], second["dataset_fingerprint"])
        self.assertEqual(first["dataset_metadata"], meta)
        self.assertEqual(len(first["dataset_fingerprint"]), 64)

    def test_invalid_metadata_and_nonfinite_fingerprint_inputs_fail(self):
        setup = {"setup_id": "x", "side": "LONG", "entry": 100, "stop": 95, "target": 110, "entry_at": "2026-11-25T10:00:00Z"}
        with self.assertRaises(ReplayLabError):
            evaluate_replay_batch(setups=[setup], candle_map={"x": []}, dataset_metadata="bad")
        candles = {"x": [{"time": "2026-11-25T10:01:00Z", "open": 100, "high": float("nan"), "low": 99, "close": 100}]}
        with self.assertRaises(ReplayLabError):
            evaluate_replay_batch(setups=[setup], candle_map=candles)

    def test_utc_sort_key_offset_normalization_and_naive_rejection(self):\n        earlier = _utc_sort_key("2026-11-25T10:00:00+02:00")\n        later = _utc_sort_key("2026-11-25T09:00:00Z")\n        self.assertLess(earlier, later)\n        with self.assertRaises(ReplayLabError):\n            _utc_sort_key("2026-11-25T09:00:00")\n\n    def test_missing_data_fails(self):
        with self.assertRaises(ReplayLabError):
            evaluate_replay_batch(setups=[{"setup_id": "x"}], candle_map={})

    def test_duplicate_setup_ids_rejected(self):
        setup = {"setup_id": "dup", "side": "LONG", "entry": 100, "stop": 95, "target": 110, "entry_at": "2026-11-25T10:00:00Z"}
        with self.assertRaisesRegex(ReplayLabError, "duplicate setup_id"):
            evaluate_replay_batch(setups=[setup, setup], candle_map={"dup": []})


if __name__ == "__main__":
    unittest.main()
