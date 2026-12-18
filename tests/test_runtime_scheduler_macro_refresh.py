from pathlib import Path
import json
import subprocess
from market_intelligence import cli

def test_scheduler_runs_macro_sync_once_then_respects_cooldown(tmp_path,monkeypatch,capsys):
    import types
    monkeypatch.setattr(cli,"settings",types.SimpleNamespace(data_dir=tmp_path/"miats-data"))
    calls=[]
    def fake_run(command,**kwargs):
        calls.append(command)
        if "sync-bls-series" in command:
            payload={"status":"SUCCESS","observations_written":117}
        elif "sync-treasury-rates" in command:
            payload={"status":"SUCCESS","observations_written":3000}
        elif "sync-cftc-cot" in command:
            payload={"status":"SUCCESS","row_count":1040}
        elif "sync-bea-release-calendar" in command:
            payload={"status":"SUCCESS","events_written":4}
        elif "analyze-macro" in command:
            payload={"status":"AVAILABLE","feature_count":640,"macro_evidence_graph_nodes":5000}
        else:
            payload={"status":"COMPLETED","batch_hash":"f"*64,"summary":{"failed":0}}
        return subprocess.CompletedProcess(command,0,json.dumps(payload),"")
    monkeypatch.setattr(subprocess,"run",fake_run)
    state_dir=tmp_path/"scheduler"
    command=["runtime-scheduler","run","--symbols","XAUUSD,NAS100","--interval-seconds","300",
        "--state-dir",str(state_dir),"--max-cycles","1","--refresh-macro",
        "--macro-refresh-interval-seconds","21600","--macro-lookback-years","5"]
    args=cli.build_parser().parse_args(command)
    assert args.func(args)==0
    assert [next((x for x in ("sync-bls-series","sync-treasury-rates","sync-cftc-cot","sync-bea-release-calendar","analyze-macro","runtime-shadow-batch") if x in row),None) for row in calls]==[
        "sync-bls-series","sync-treasury-rates","sync-treasury-rates","sync-cftc-cot","sync-cftc-cot","sync-bea-release-calendar","analyze-macro","runtime-shadow-batch"]
    events=[json.loads(line) for line in (state_dir/"scheduler_events.jsonl").read_text().splitlines()]
    summary=events[-1]["source_sync"]["macro_refresh"]
    assert summary["status"]=="COMPLETED"
    assert summary["sources"]["bls_series"]["observations_written"]==117
    assert summary["sources"]["cftc_gold"]["row_count"]==1040
    assert summary["sources"]["cftc_nasdaq"]["row_count"]==1040
    assert summary["sources"]["bea_release_calendar"]["events_written"]==4
    assert summary["sources"]["macro_context"]["macro_evidence_graph_nodes"]==5000
    assert "https://" not in json.dumps(summary)
    assert json.loads(capsys.readouterr().out)["cycles_completed"]==1

    calls.clear()
    args=cli.build_parser().parse_args(command)
    assert args.func(args)==0
    assert len(calls)==1 and "runtime-shadow-batch" in calls[0]
    events=[json.loads(line) for line in (state_dir/"scheduler_events.jsonl").read_text().splitlines()]
    assert events[-1]["source_sync"]["macro_refresh"]["status"]=="SKIPPED_FRESH"
    capsys.readouterr()

    from market_intelligence.macro_source_refresh import load_macro_refresh_state,record_macro_refresh_attempt
    previous=load_macro_refresh_state(tmp_path/"miats-data"/"macro")
    record_macro_refresh_attempt(tmp_path/"miats-data"/"macro",
        attempted_at="2026-12-17T00:00:00Z",source_status=previous["source_status"],
        status="COMPLETED",profile=previous["profile"])
    calls.clear()
    args=cli.build_parser().parse_args(command)
    assert args.func(args)==0
    assert [next((x for x in ("sync-bls-series","sync-treasury-rates","sync-cftc-cot","sync-bea-release-calendar","analyze-macro","runtime-shadow-batch") if x in row),None) for row in calls]==[
        "sync-bls-series","sync-treasury-rates","sync-treasury-rates","sync-cftc-cot","sync-cftc-cot","sync-bea-release-calendar","analyze-macro","runtime-shadow-batch"]
    capsys.readouterr()

def test_scheduler_marks_macro_sync_failure_but_still_runs_market_batch(tmp_path,monkeypatch,capsys):
    import types
    monkeypatch.setattr(cli,"settings",types.SimpleNamespace(data_dir=tmp_path/"miats-data"))
    calls=[]
    def fake_run(command,**kwargs):
        calls.append(command)
        if "sync-bls-series" in command:
            return subprocess.CompletedProcess(command,1,json.dumps({"status":"FAILED"}),"")
        if "sync-treasury-rates" in command:
            return subprocess.CompletedProcess(command,0,json.dumps({"status":"SUCCESS"}),"")
        if "sync-cftc-cot" in command:
            return subprocess.CompletedProcess(command,0,json.dumps({"status":"SUCCESS","row_count":10}),"")
        if "sync-bea-release-calendar" in command:
            return subprocess.CompletedProcess(command,0,json.dumps({"status":"SUCCESS","events_written":4}),"")
        if "analyze-macro" in command:
            return subprocess.CompletedProcess(command,0,json.dumps({"status":"AVAILABLE","feature_count":2}),"")
        return subprocess.CompletedProcess(command,0,json.dumps({"status":"COMPLETED","batch_hash":"d"*64,"summary":{"failed":0}}),"")
    monkeypatch.setattr(subprocess,"run",fake_run)
    state_dir=tmp_path/"scheduler"
    args=cli.build_parser().parse_args(["runtime-scheduler","run","--symbols","XAUUSD",
        "--interval-seconds","300","--state-dir",str(state_dir),"--max-cycles","1","--refresh-macro"])
    assert args.func(args)==2
    assert "runtime-shadow-batch" in calls[-1]
    events=[json.loads(line) for line in (state_dir/"scheduler_events.jsonl").read_text().splitlines()]
    assert events[-1]["status"]=="COMPLETED_WITH_FAILURES"
    assert events[-1]["reason_code"]=="MACRO_SOURCE_SYNC_INCOMPLETE"
    assert events[-1]["source_sync"]["macro_refresh"]["sources"]["bls_series"]["status"]=="FAILED"
    alerts=(state_dir/"scheduler_alerts.jsonl").read_text().splitlines()
    assert json.loads(alerts[0])["reason_code"]=="MACRO_SOURCE_SYNC_INCOMPLETE"
    report=json.loads(capsys.readouterr().out)
    assert report["status"]=="COMPLETED_WITH_FAILURES" and report["cycles_failed"]==1

def test_partial_refresh_retry_reuses_successful_sources(tmp_path,monkeypatch,capsys):
    import types
    from market_intelligence.macro_source_refresh import load_macro_refresh_state,record_macro_refresh_attempt
    monkeypatch.setattr(cli,"settings",types.SimpleNamespace(data_dir=tmp_path/"miats-data"))
    calls=[];fail_gold=True
    def fake_run(command,**kwargs):
        nonlocal fail_gold
        calls.append(command)
        if "sync-bls-series" in command: payload={"status":"SUCCESS","observations_written":5}
        elif "sync-treasury-rates" in command: payload={"status":"SUCCESS","observations_written":8}
        elif "sync-cftc-cot" in command:
            if "GOLD" in command and fail_gold:
                payload={"status":"FAILED"};return subprocess.CompletedProcess(command,1,json.dumps(payload),"")
            payload={"status":"SUCCESS","row_count":1040}
        elif "sync-bea-release-calendar" in command: payload={"status":"SUCCESS","events_written":4}
        elif "analyze-macro" in command: payload={"status":"AVAILABLE","feature_count":4}
        else: payload={"status":"COMPLETED","batch_hash":"e"*64,"summary":{"failed":0}}
        return subprocess.CompletedProcess(command,0,json.dumps(payload),"")
    monkeypatch.setattr(subprocess,"run",fake_run)
    common=["runtime-scheduler","run","--symbols","XAUUSD","--interval-seconds","300",
        "--max-cycles","1","--refresh-macro","--macro-refresh-interval-seconds","86400",
        "--macro-refresh-retry-seconds","900","--state-dir"]
    args=cli.build_parser().parse_args(common+[str(tmp_path/"scheduler-1")])
    assert args.func(args)==2
    capsys.readouterr()
    old=load_macro_refresh_state(tmp_path/"miats-data"/"macro")
    record_macro_refresh_attempt(tmp_path/"miats-data"/"macro",
        attempted_at="2026-12-17T00:00:00Z",source_status=old["source_status"],
        status="PARTIAL",profile=old["profile"])
    fail_gold=False;calls.clear()
    args=cli.build_parser().parse_args(common+[str(tmp_path/"scheduler-2")])
    assert args.func(args)==0
    assert len(calls)==2
    assert "sync-cftc-cot" in calls[0] and "GOLD" in calls[0]
    assert "runtime-shadow-batch" in calls[1]
    events=[json.loads(line) for line in (tmp_path/"scheduler-2"/"scheduler_events.jsonl").read_text().splitlines()]
    status=events[-1]["source_sync"]["macro_refresh"]["sources"]
    assert status["bls_series"]["reused_from_previous_attempt"] is True
    assert status["macro_context"]["reused_from_previous_attempt"] is True
    assert status["cftc_gold"]["status"]=="SUCCESS"
    assert json.loads(capsys.readouterr().out)["cycles_completed"]==1

