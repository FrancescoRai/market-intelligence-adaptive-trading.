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


def test_global_context_requires_source_identity_and_reports_duplicate_ids(tmp_path):
    folder=tmp_path/"rates";folder.mkdir()
    (folder/"records.json").write_text(json.dumps({"observations":[
        {"observation_id":"dup","source":"provider","observed_at":"2026-11-27T10:00:00Z","available_at":"2026-11-27T10:00:00Z","values":{"yield":4.1}},
        {"observation_id":"dup","source":"provider","observed_at":"2026-11-27T11:00:00Z","available_at":"2026-11-27T11:00:00Z","values":{"yield":4.2}},
        {"observation_id":"missing-source","observed_at":"2026-11-27T11:00:00Z","available_at":"2026-11-27T11:00:00Z","values":{"yield":4.2}}
    ]}),encoding="utf-8")
    report=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    assert report["domains"]["rates"]["count"]==1
    reasons=[x.get("reason") for x in report["coverage"]["issues"]]
    assert "DUPLICATE_OBSERVATION_ID" in reasons
    assert "MISSING_SOURCE" in reasons


def test_global_context_exposes_unassessed_and_source_policy_freshness(tmp_path):
    folder=tmp_path/"macro";folder.mkdir()
    (folder/"records.json").write_text(json.dumps({"observations":[
        {"observation_id":"no-policy","source":"provider","observed_at":"2026-11-27T10:00:00Z","available_at":"2026-11-27T10:00:00Z","values":{"cpi":2.5}},
        {"observation_id":"stale","source":"provider","observed_at":"2026-11-20T10:00:00Z","available_at":"2026-11-20T10:00:00Z","max_age_seconds":3600,"values":{"cpi":2.3}}
    ]}),encoding="utf-8")
    report=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    rows=report["domains"]["macro"]["records"]
    by_id={row["observation_id"]:row for row in rows}
    assert by_id["no-policy"]["freshness_status"]=="FRESHNESS_UNASSESSED"
    assert by_id["stale"]["freshness_status"]=="STALE"
    assert report["coverage"]["stale_observation_count"]==1
    assert report["coverage"]["freshness_unassessed_count"]==1


def test_global_context_rejects_nonfinite_values_without_crashing_context(tmp_path):
    folder=tmp_path/"rates";folder.mkdir()
    (folder/"bad.json").write_text('{"observations":[{"observation_id":"n","source":"p","observed_at":"2026-11-27T10:00:00Z","available_at":"2026-11-27T10:00:00Z","values":{"yield":NaN}}]}',encoding="utf-8")
    report=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    assert report["domains"]["rates"]["count"]==0
    assert report["coverage"]["issues"]


def test_global_context_rejects_observation_after_available_time(tmp_path):
 folder=tmp_path/"macro";folder.mkdir()
 (folder/"records.json").write_text(json.dumps({"observations":[{"observation_id":"bad-time-order","source":"provider","observed_at":"2026-11-27T13:00:00Z","available_at":"2026-11-27T11:00:00Z","values":{"cpi":2.5}}]}),encoding="utf-8")
 result=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
 assert result["domains"]["macro"]["count"]==0
 assert result["coverage"]["issues"][0]["reason"]=="OBSERVATION_TIME_ORDER_INVALID"


def test_legacy_observation_without_explicit_id_gets_stable_derived_identity(tmp_path):
    folder=tmp_path/"rates";folder.mkdir()
    row={"source":"provider","observed_at":"2026-11-27T10:00:00Z","available_at":"2026-11-27T10:00:00Z","values":{"yield":4.1}}
    (folder/"records.json").write_text(json.dumps({"observations":[row]}),encoding="utf-8")
    first=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    second=build_global_market_context(tmp_path,as_of="2026-11-27T12:00:00Z")
    record=first["domains"]["rates"]["records"][0]
    assert record["observation_id"].startswith("derived_")
    assert record["observation_id_status"]=="DERIVED_FROM_IMMUTABLE_SOURCE_ROW"
    assert record["observation_id"]==second["domains"]["rates"]["records"][0]["observation_id"]
    assert first["coverage"]["derived_identity_count"]==1
