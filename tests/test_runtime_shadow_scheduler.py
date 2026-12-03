import json

import pytest

from market_intelligence.runtime_shadow_scheduler import (
    RuntimeShadowSchedulerError,
    audit_shadow_scheduler,
    run_periodic_shadow_scheduler,
)


def test_scheduler_restarts_interrupted_cycle_with_same_cutoff_and_resume_flag(tmp_path):
    def interrupted(*_):
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        run_periodic_shadow_scheduler(run_cycle=interrupted, state_dir=tmp_path,
            interval_seconds=5, max_cycles=1)
    before = audit_shadow_scheduler(tmp_path)
    assert before["pending_cycle_ids"] == ["cycle-00000001"]

    calls = []
    result = run_periodic_shadow_scheduler(
        run_cycle=lambda cycle_id, cutoff, resume: calls.append((cycle_id, cutoff, resume)) or {"status": "COMPLETED", "batch_hash": "a" * 64},
        state_dir=tmp_path, interval_seconds=5, max_cycles=1)
    assert calls[0][0] == "cycle-00000001" and calls[0][2] is True
    assert calls[0][1].endswith("Z")
    assert result["cycles_completed"] == 1
    assert audit_shadow_scheduler(tmp_path)["pending_cycle_ids"] == []


def test_scheduler_prepares_sources_before_cutoff_and_reuses_context_on_resume(tmp_path):
    from datetime import datetime, timezone

    order=[]
    context={"source_sync":{"status":"COMPLETED","raw_payload_sha256":["a"*64]}}
    def prepare(cycle_id,resume,previous):
        order.append(("prepare",resume))
        return previous if resume else context
    def clock():
        order.append(("clock",None))
        return datetime(2026,1,1,tzinfo=timezone.utc)
    def interrupted(*_):
        raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        run_periodic_shadow_scheduler(run_cycle=interrupted,prepare_cycle=prepare,
            state_dir=tmp_path,interval_seconds=5,max_cycles=1,clock_fn=clock)
    assert order[:2]==[("prepare",False),("clock",None)]
    start=json.loads((tmp_path/"scheduler_events.jsonl").read_text().splitlines()[0])
    assert start["cycle_context"]==context

    resumed=[]
    def complete(cycle_id,cutoff,is_resume):
        resumed.append((cycle_id,cutoff,is_resume))
        return {"status":"COMPLETED","batch_hash":"b"*64}
    run_periodic_shadow_scheduler(run_cycle=complete,prepare_cycle=prepare,
        state_dir=tmp_path,interval_seconds=5,max_cycles=1,clock_fn=clock)
    assert order[3]==("prepare",True)
    assert resumed[0][0]==start["cycle_id"] and resumed[0][1]==start["cutoff"] and resumed[0][2] is True


def test_scheduler_persists_alert_on_cycle_failure_and_audits_journal(tmp_path):
    result = run_periodic_shadow_scheduler(
        run_cycle=lambda *_: {"status": "COMPLETED_WITH_FAILURES", "batch_hash": "b" * 64},
        state_dir=tmp_path, interval_seconds=5, max_cycles=1)
    alerts = [json.loads(row) for row in (tmp_path / "scheduler_alerts.jsonl").read_text().splitlines()]
    assert result["cycles_failed"] == 1
    assert alerts[0]["reason_code"] == "SHADOW_BATCH_FAILED"
    assert audit_shadow_scheduler(tmp_path)["status"] == "VALID"


def test_scheduler_rejects_bad_interval_and_tampered_journal(tmp_path):
    with pytest.raises(RuntimeShadowSchedulerError, match="at least 5"):
        run_periodic_shadow_scheduler(run_cycle=lambda *_: {"status": "COMPLETED"},
            state_dir=tmp_path, interval_seconds=1, max_cycles=1)
    run_periodic_shadow_scheduler(run_cycle=lambda *_: {"status": "COMPLETED"},
        state_dir=tmp_path, interval_seconds=5, max_cycles=1)
    journal = tmp_path / "scheduler_events.jsonl"
    journal.write_text(journal.read_text().replace("COMPLETED", "CHANGED"))
    with pytest.raises(RuntimeShadowSchedulerError, match="integrity"):
        audit_shadow_scheduler(tmp_path)


def test_runtime_scheduler_cli_commands_are_registered():
    from market_intelligence.cli import build_parser
    run = build_parser().parse_args(["runtime-scheduler", "run", "--symbols", "EURUSD",
        "--interval-seconds", "60", "--state-dir", "state/scheduler", "--max-cycles", "1"])
    verify = build_parser().parse_args(["runtime-scheduler", "verify", "--state-dir", "state/scheduler"])
    assert run.func.__name__ == "cmd_runtime_scheduler"
    assert run.news_feed_config_json is None
    assert run.invoke_local_model is False
    assert verify.func.__name__ == "cmd_runtime_scheduler_audit"


def test_scheduler_cli_launches_review_only_batch_and_passes_incident_ledger(tmp_path, monkeypatch, capsys):
    import subprocess
    from market_intelligence.cli import build_parser
    seen = []
    monkeypatch.setattr(subprocess, "run", lambda command, **kwargs: seen.append((command, kwargs)) or
        subprocess.CompletedProcess(command, 0, json.dumps({"status": "COMPLETED",
            "batch_hash": "c" * 64, "summary": {"failed": 0}}), ""))
    args = build_parser().parse_args(["runtime-scheduler", "run", "--symbols", "EURUSD",
        "--interval-seconds", "5", "--state-dir", str(tmp_path), "--max-cycles", "1"])
    assert args.func(args) == 0
    command, kwargs = seen[0]
    assert "runtime-shadow-batch" in command
    assert "--incident-ledger" in command and "--checkpoint" in command
    assert "--resume" not in command
    assert kwargs["capture_output"] is True and kwargs["check"] is False
    assert json.loads(capsys.readouterr().out)["live_trading_enabled"] is False


def test_scheduler_can_refresh_opt_in_news_before_batch_and_journal_source_hashes(tmp_path, monkeypatch, capsys):
    import subprocess
    import types
    from market_intelligence import cli

    monkeypatch.setattr(cli, "settings", types.SimpleNamespace(data_dir=tmp_path / "miats-data"))
    calls = []
    def fake_run(command, **kwargs):
        calls.append(command)
        if "news-rss-ingest" in command:
            payload={"status":"COMPLETED","feeds":[{"feed_id":"fed","status":"SNAPSHOT_PERSISTED",
                "record_count":2,"raw_payload_sha256":"a"*64,"path":"not-journaled"}]}
            return subprocess.CompletedProcess(command,0,json.dumps(payload),"")
        payload={"status":"COMPLETED","batch_hash":"b"*64,"summary":{"failed":0}}
        return subprocess.CompletedProcess(command,0,json.dumps(payload),"")
    monkeypatch.setattr(subprocess,"run",fake_run)
    config=tmp_path/"feeds.json"; config.write_text('[{"feed_id":"fed","publisher":"Fed","url":"https://example.com/feed.xml"}]')
    args=cli.build_parser().parse_args(["runtime-scheduler","run","--symbols","XAUUSD",
        "--interval-seconds","5","--state-dir",str(tmp_path/"scheduler"),"--max-cycles","1",
        "--news-feed-config-json",str(config),"--market-data-root",str(tmp_path/"ohlc-root"),
        "--invoke-local-model","--local-model","qwen3:8b"])

    assert args.func(args)==0
    assert len(calls)==2 and "news-rss-ingest" in calls[0] and "runtime-shadow-batch" in calls[1]
    assert "--market-data-root" in calls[1] and str(tmp_path/"ohlc-root") in calls[1]
    assert "--invoke-local-model" in calls[1] and "--local-model" in calls[1] and "qwen3:8b" in calls[1]
    events=[json.loads(line) for line in (tmp_path/"scheduler"/"scheduler_events.jsonl").read_text().splitlines()]
    terminal=events[-1]
    assert terminal["source_sync"]["persisted_feed_ids"]==["fed"]
    assert terminal["source_sync"]["raw_payload_sha256"]==["a"*64]
    assert terminal["source_sync"]["feed_config_sha256"]==__import__("hashlib").sha256(config.read_bytes()).hexdigest()
    assert "not-journaled" not in json.dumps(terminal)
    assert json.loads(capsys.readouterr().out)["live_trading_enabled"] is False


def test_scheduler_marks_partial_news_ingestion_while_preserving_batch_review(tmp_path, monkeypatch, capsys):
    import subprocess
    from market_intelligence import cli

    calls=[]
    def fake_run(command, **kwargs):
        calls.append(command)
        if "news-rss-ingest" in command:
            payload={"status":"PARTIAL","feeds":[{"feed_id":"bls","status":"FAILED","error":"HTTP 403"}]}
            return subprocess.CompletedProcess(command,2,json.dumps(payload),"")
        payload={"status":"COMPLETED","batch_hash":"c"*64,"summary":{"failed":0}}
        return subprocess.CompletedProcess(command,0,json.dumps(payload),"")
    monkeypatch.setattr(subprocess,"run",fake_run)
    config=tmp_path/"feeds.json"; config.write_text('[{"feed_id":"bls","publisher":"BLS","url":"https://example.com/feed.xml"}]')
    args=cli.build_parser().parse_args(["runtime-scheduler","run","--symbols","XAUUSD",
        "--interval-seconds","5","--state-dir",str(tmp_path/"scheduler"),"--max-cycles","1",
        "--news-feed-config-json",str(config)])

    assert args.func(args)==2
    assert len(calls)==2 and "news-rss-ingest" in calls[0] and "runtime-shadow-batch" in calls[1]
    events=[json.loads(line) for line in (tmp_path/"scheduler"/"scheduler_events.jsonl").read_text().splitlines()]
    alert=json.loads((tmp_path/"scheduler"/"scheduler_alerts.jsonl").read_text().splitlines()[0])
    assert events[-1]["reason_code"]=="NEWS_INGESTION_INCOMPLETE"
    assert events[-1]["source_sync"]["failed_feed_ids"]==["bls"]
    assert events[-1]["batch_hash"]=="c"*64
    assert alert["reason_code"]=="NEWS_INGESTION_INCOMPLETE"
    assert "HTTP 403" not in json.dumps(events+ [alert])
    assert json.loads(capsys.readouterr().out)["live_trading_enabled"] is False
