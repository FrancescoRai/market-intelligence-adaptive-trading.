import json, tempfile
from pathlib import Path
import pytest
from market_intelligence.forecast_pipeline_orchestrator import run_forecast_pipeline

def test_pipeline_config_fingerprint_mismatch_blocks_resume(tmp_path):
 config=tmp_path/"c.json"; config.write_text(json.dumps({"freeze_jobs":[],"outcome_jobs":[]}),encoding="utf-8")
 state=tmp_path/"state.json"
 report=run_forecast_pipeline(config,tmp_path/"ledger",state_path=state)
 assert report["run_id"].startswith("pipeline_")
 assert state.exists()
 with pytest.raises(ValueError):
  run_forecast_pipeline(config,tmp_path/"ledger",as_of="2026-11-27T00:00:00Z",resume=True,state_path=state)

def test_pipeline_completed_run_requires_new_identity(tmp_path):
 config=tmp_path/"c.json"; config.write_text(json.dumps({"freeze_jobs":[],"outcome_jobs":[]}),encoding="utf-8")
 state=tmp_path/"state.json"
 run_forecast_pipeline(config,tmp_path/"ledger",state_path=state)
 with pytest.raises(ValueError):
  run_forecast_pipeline(config,tmp_path/"ledger",resume=True,state_path=state)
