import json
from pathlib import Path
import pytest
from market_intelligence.forecast_pipeline_orchestrator import run_forecast_pipeline

def test_config_validation(tmp_path):
    p=tmp_path/"config.json"; p.write_text("[]",encoding="utf-8")
    with pytest.raises(ValueError): run_forecast_pipeline(p,tmp_path/"ledger")

def test_pipeline_empty_config_report(tmp_path):
    p=tmp_path/"config.json"; p.write_text(json.dumps({"freeze_jobs":[],"outcome_jobs":[],"as_of":"2026-11-26T12:00:00Z"}),encoding="utf-8")
    report=run_forecast_pipeline(p,tmp_path/"ledger")
    assert report["schema_version"]=="forecast-pipeline-report/0.1.0"
    assert report["execution_authorized"] is False
    assert report["freeze_jobs"]==[]
    assert report["outcome_jobs"]==[]


def test_skipped_not_mature_is_not_cached_for_resume():
    from market_intelligence.forecast_pipeline_orchestrator import _cached
    state={"checkpoints":[{"phase":"outcome:0","status":"COMPLETED","details":{"result":{"status":"SKIPPED_NOT_MATURE","forecast_id":"f1"}}}]}
    assert _cached(state,"outcome:0") is None


def test_failed_job_is_not_cached_for_resume():
    from market_intelligence.forecast_pipeline_orchestrator import _cached
    state={"checkpoints":[{"phase":"outcome:0","status":"COMPLETED","details":{"result":{"status":"FAILED","error":"temporary"}}}]}
    assert _cached(state,"outcome:0") is None


def test_latest_running_checkpoint_invalidates_older_success():
    from market_intelligence.forecast_pipeline_orchestrator import _cached
    state={"checkpoints":[
      {"phase":"freeze:0","status":"COMPLETED","details":{"result":{"status":"FROZEN","forecast_id":"old"}}},
      {"phase":"freeze:0","status":"RUNNING","details":{}}
    ]}
    assert _cached(state,"freeze:0") is None


def test_latest_completed_checkpoint_returns_latest_result():
    from market_intelligence.forecast_pipeline_orchestrator import _cached
    state={"checkpoints":[
      {"phase":"freeze:0","status":"COMPLETED","details":{"result":{"status":"FROZEN","forecast_id":"old"}}},
      {"phase":"freeze:0","status":"COMPLETED","details":{"result":{"status":"FROZEN","forecast_id":"new"}}}
    ]}
    assert _cached(state,"freeze:0")["forecast_id"] == "new"


def test_pipeline_waiting_for_maturity_remains_nonterminal():
    from market_intelligence.forecast_pipeline_orchestrator import _awaiting_maturity
    assert _awaiting_maturity([{"status":"SKIPPED_NOT_MATURE"}]) is True
    assert _awaiting_maturity([{"status":"RECORDED"}]) is False
    assert _awaiting_maturity([]) is False


def test_pipeline_status_reports_partial_failure_and_nonterminal():
    from market_intelligence.forecast_pipeline_orchestrator import _pipeline_status, _has_failures
    freeze = [{"status":"FAILED"}]
    outcomes = [{"status":"RECORDED"}]
    assert _pipeline_status(freeze, outcomes) == "PARTIAL_FAILURE"
    assert _has_failures(freeze, outcomes) is True


def test_maturity_waiting_takes_precedence_over_partial_failure():
    from market_intelligence.forecast_pipeline_orchestrator import _pipeline_status
    assert _pipeline_status([{ "status":"FAILED" }], [{"status":"SKIPPED_NOT_MATURE"}]) == "AWAITING_OUTCOME_MATURITY"


def test_success_pipeline_status():
    from market_intelligence.forecast_pipeline_orchestrator import _pipeline_status
    assert _pipeline_status([{ "status":"FROZEN" }], [{"status":"RECORDED"}]) == "COMPLETED"
