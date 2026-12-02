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
