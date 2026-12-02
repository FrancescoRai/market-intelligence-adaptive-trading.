import json
import hashlib

from market_intelligence.chronological_research_split import build_chronological_split_manifest
from market_intelligence.replay_lab import fingerprint_replay_dataset
from market_intelligence.replay_lab_cli import main


def test_replay_lab_cli_runs_split_bound_report_atomically(tmp_path,capsys):
    setups=[{"setup_id":"s1","side":"LONG","entry":100,"stop":95,"target":110,
        "entry_at":"2026-11-25T09:00:00Z","costs_r":"0.1"}]
    candles={"s1":[{"time":"2026-11-25T09:15:00Z","open":100,"high":111,"low":99,"close":108}]}
    metadata={"source":"fixture","source_version":"v1","coverage_start":"2026-11-25T00:00:00Z",
        "coverage_end":"2026-11-28T00:00:00Z","timezone":"UTC","instrument_mapping":"XAUUSD"}
    manifest=build_chronological_split_manifest(
        dataset_fingerprint=fingerprint_replay_dataset(setups=setups,candle_map=candles,dataset_metadata=metadata),
        periods=[{"label":"train","role":"TRAIN","start":"2026-11-25T00:00:00Z","end":"2026-11-25T23:59:59Z"},
            {"label":"test","role":"TEST","start":"2026-11-26T00:00:00Z","end":"2026-11-28T00:00:00Z"}])
    paths={name:tmp_path/(name+".json") for name in ("setups","candles","metadata","split")}
    for name,value in (("setups",setups),("candles",candles),("metadata",metadata),("split",manifest)):
        paths[name].write_text(json.dumps(value),encoding="utf-8")
    output=tmp_path/"reports"/"report.json"
    code=main(["--setups-json",str(paths["setups"]),"--candles-json",str(paths["candles"]),
        "--dataset-metadata-json",str(paths["metadata"]),"--split-manifest-json",str(paths["split"]),"--output",str(output)])
    summary=json.loads(capsys.readouterr().out)
    report=json.loads(output.read_text(encoding="utf-8"))
    assert code==0 and summary["status"]=="WRITTEN"
    assert report["schema"]=="replay-lab/0.5"
    assert report["validation_claim"]=="NOT_ESTABLISHED"
    assert {x["role"] for x in report["split_metrics"]}=={"TRAIN","TEST"}
    assert report["metrics"] is None and report["metrics_scope"]=="BY_SPLIT_ROLE"
    assert report["trading_authorized"] is False
    claimed=report.pop("report_hash")
    canonical=json.dumps(report,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    assert claimed==hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def test_replay_lab_cli_rejects_duplicate_json_keys(tmp_path,capsys):
    setups=tmp_path/"setups.json";setups.write_text('[{"setup_id":"x","setup_id":"y"}]',encoding="utf-8")
    candles=tmp_path/"candles.json";candles.write_text("{}",encoding="utf-8")
    metadata=tmp_path/"metadata.json";metadata.write_text("{}",encoding="utf-8")
    code=main(["--setups-json",str(setups),"--candles-json",str(candles),"--dataset-metadata-json",str(metadata),"--output",str(tmp_path/"out.json")])
    assert code==2
    assert json.loads(capsys.readouterr().out)["status"]=="BLOCKED"
