import json
from pathlib import Path
from market_intelligence.ledger_reconciliation import reconcile_forecast_ledger
from market_intelligence.forecast_ledger import record_forecast

def sample_forecast():
    return {"forecast_id":"test-f1","record_type":"NO_TRADE","instrument":"XAUUSD","timeframe":"M15","issued_at":"2026-11-26T09:00:00Z","information_cutoff":"2026-11-26T08:59:00Z","horizon_start_at":"2026-11-26T09:00:00Z","horizon_end_at":"2026-11-26T10:00:00Z","model_version":"test","scenario":None,"no_trade_reason":"test gate blocked","evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":100},"evidence_refs":[]}

def test_reconciliation_reports_empty_outcome_as_no_outcome(tmp_path):
    record_forecast(tmp_path,sample_forecast())
    report=reconcile_forecast_ledger(tmp_path)
    assert report["status"]=="HEALTHY"
    assert report["forecast_records"]==1
    assert report["healthy_forecasts"][0]["status"]=="NO_OUTCOME"
    assert report["read_only"]

def test_reconciliation_detects_orphan_outcome_directory(tmp_path):
    record_forecast(tmp_path,sample_forecast())
    (tmp_path/"outcomes"/"missing-forecast").mkdir(parents=True)
    report=reconcile_forecast_ledger(tmp_path)
    assert report["status"]=="INCONSISTENT"
    assert any(issue["kind"]=="ORPHAN_OUTCOME_DIRECTORY" for issue in report["issues"])

def test_reconciliation_detects_hash_corruption(tmp_path):
    record_forecast(tmp_path,sample_forecast())
    path=tmp_path/"forecasts"/"test-f1.json"
    envelope=json.loads(path.read_text())
    envelope["payload"]["no_trade_reason"]="tampered"
    path.write_text(json.dumps(envelope))
    report=reconcile_forecast_ledger(tmp_path)
    assert report["status"]=="INCONSISTENT"
    assert any(issue["kind"]=="INVALID_FORECAST" for issue in report["issues"])

def test_reconciliation_does_not_repair_or_mutate(tmp_path):
    record_forecast(tmp_path,sample_forecast())
    before=(tmp_path/"forecasts"/"test-f1.json").read_bytes()
    reconcile_forecast_ledger(tmp_path)
    after=(tmp_path/"forecasts"/"test-f1.json").read_bytes()
    assert before==after
