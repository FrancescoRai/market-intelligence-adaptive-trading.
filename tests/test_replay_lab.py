import unittest
from market_intelligence.replay_lab import evaluate_replay_batch, ReplayLabError, _utc_sort_key, fingerprint_replay_dataset
from market_intelligence.chronological_research_split import build_chronological_split_manifest
import hashlib,json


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
        self.assertEqual(r["schema"], "replay-lab/0.5")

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

    def test_utc_sort_key_offset_normalization_and_naive_rejection(self):
        earlier = _utc_sort_key("2026-11-25T10:00:00+02:00")
        later = _utc_sort_key("2026-11-25T09:00:00Z")
        self.assertLess(earlier, later)
        with self.assertRaises(ReplayLabError):
            _utc_sort_key("2026-11-25T09:00:00")

    def test_missing_data_fails(self):
        with self.assertRaises(ReplayLabError):
            evaluate_replay_batch(setups=[{"setup_id": "x"}], candle_map={})

    def test_duplicate_setup_ids_rejected(self):
        setup = {"setup_id": "dup", "side": "LONG", "entry": 100, "stop": 95, "target": 110, "entry_at": "2026-11-25T10:00:00Z"}
        with self.assertRaisesRegex(ReplayLabError, "duplicate setup_id"):
            evaluate_replay_batch(setups=[setup, setup], candle_map={"dup": []})

    def test_chronological_split_cannot_use_later_period_exit_candles(self):
        train={"setup_id":"train","side":"LONG","entry":100,"stop":95,"target":110,
            "entry_at":"2026-11-25T09:00:00Z"}
        test={"setup_id":"test","side":"LONG","entry":100,"stop":95,"target":110,
            "entry_at":"2026-11-27T09:00:00Z"}
        candle=lambda time,high:{"time":time,"open":100,"high":high,"low":99,"close":100}
        candles={
            "train":[candle("2026-11-25T09:15:00Z",101),candle("2026-11-27T09:15:00Z",111)],
            "test":[candle("2026-11-27T09:15:00Z",111)]}
        setups=[train,test]
        split=build_chronological_split_manifest(dataset_fingerprint=fingerprint_replay_dataset(setups=setups,candle_map=candles),periods=[
            {"label":"development","role":"TRAIN","start":"2026-11-25T00:00:00Z","end":"2026-11-25T23:59:59Z"},
            {"label":"holdout","role":"TEST","start":"2026-11-26T00:00:00Z","end":"2026-11-28T00:00:00Z"}])
        result=evaluate_replay_batch(setups=setups,candle_map=candles,split_manifest=split)
        by_id={row["setup_id"]:row for row in result["results"]}
        assert by_id["train"]["status"]=="OPEN_AT_REPLAY_END"
        assert by_id["test"]["status"]=="CLOSED"
        role_metrics={row["role"]:row for row in result["split_metrics"]}
        assert role_metrics["TRAIN"]["closed_count"]==0
        assert role_metrics["TEST"]["closed_count"]==1
        assert result["metrics"] is None
        assert result["metrics_scope"]=="BY_SPLIT_ROLE"

    def test_split_manifest_integrity_and_dataset_binding_are_required(self):
        setup={"setup_id":"x","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T09:00:00Z"}
        candles={"x":[{"time":"2026-11-25T09:15:00Z","open":100,"high":111,"low":99,"close":108}]}
        manifest=build_chronological_split_manifest(dataset_fingerprint=fingerprint_replay_dataset(setups=[setup],candle_map=candles),periods=[
            {"label":"train","role":"TRAIN","start":"2026-11-25T00:00:00Z","end":"2026-11-26T00:00:00Z"},
            {"label":"test","role":"TEST","start":"2026-11-26T00:00:01Z","end":"2026-11-27T00:00:00Z"}])
        altered={**manifest,"dataset_fingerprint":"0"*64}
        altered.pop("manifest_hash")
        altered["manifest_hash"]=hashlib.sha256(json.dumps(altered,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        with self.assertRaisesRegex(ReplayLabError,"dataset fingerprint mismatch"):
            evaluate_replay_batch(setups=[setup],candle_map=candles,split_manifest=altered)
        with self.assertRaisesRegex(ReplayLabError,"hash mismatch"):
            evaluate_replay_batch(setups=[setup],candle_map=candles,split_manifest={**manifest,"manifest_hash":"0"*64})


if __name__ == "__main__":
    unittest.main()
