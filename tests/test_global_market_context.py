from pathlib import Path
import json
from market_intelligence.global_market_context import build_global_market_context


def test_global_context_excludes_post_cutoff_and_reports_missing_domains(tmp_path):
    folder=tmp_path/"rates"; folder.mkdir()
    (folder/"snapshot.json").write_text(json.dumps({"observations":[
        {"observation_id":"past","source":"test","observed_at":"2026-11-27T10:00:00Z",
         "available_at":"2026-11-27T10:00:00Z","values":{"yield":4.1}},
        {"observation_id":"future","source":"test","observed_at":"2026-11-27T13:00:00Z",
         "available_at":"2026-11-27T13:00:00Z","values":{"yield":4.2}}
    ]}),encoding="utf-8")
    report=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    assert report["domains"]["rates"]["count"] == 1
    assert report["domains"]["rates"]["records"][0]["observation_id"] == "past"
    assert report["coverage"]["available_domains"] == 1
    assert "options" in report["coverage"]["missing_domains"]


def test_global_context_handles_empty_archives(tmp_path):
    report=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    assert report["status"] == "INSUFFICIENT_DATA"
    assert report["coverage"]["observation_count"] == 0
