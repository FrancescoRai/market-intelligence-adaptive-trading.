"""Tests for read-only outcome evaluation; intentionally not executed."""
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import pytest
from market_intelligence.forecast_outcome_evaluator import _utc, OPS

def test_threshold_operators_are_explicit():
    assert OPS["gt"](2,1)
    assert OPS["lte"](1,1)
    assert not OPS["lt"](1,1)

def test_utc_requires_timezone():
    with pytest.raises(ValueError):
        _utc("2026-01-01T00:00:00")

from market_intelligence import forecast_outcome_evaluator as evaluator


def test_future_issued_forecast_is_excluded_at_cutoff(monkeypatch, tmp_path):
    forecast = {"record_type":"FORECAST", "instrument":"XAUUSD",
        "forecast_id":"future1", "issued_at":"2026-11-27T12:00:00Z",
        "information_cutoff":"2026-11-27T11:59:00Z",
        "horizon_end_at":"2026-11-27T12:30:00Z",
        "evaluation":{"timeframe":"H1","operator":"gt","threshold":1}}
    monkeypatch.setattr(evaluator, "list_forecasts", lambda root: [forecast])
    monkeypatch.setattr(evaluator, "load_outcomes", lambda root, fid: [])
    result=evaluator.evaluate_forecast_thresholds(symbol="XAUUSD",as_of="2026-11-27T11:00:00Z",ledger_root=tmp_path)
    assert result["evaluated_candidates"] == []
    assert result["skipped"][0]["status"] == "FORECAST_NOT_VISIBLE_AT_CUTOFF"

def test_persistence_bridge_is_explicit_and_passes_frozen_outcome(monkeypatch, tmp_path):
    calls=[]
    monkeypatch.setattr(evaluator, "record_outcome", lambda root, payload: calls.append((root,payload)) or tmp_path/"record.json")
    candidate={"forecast_id":"fc1","outcome_id":"oc1","outcome_status":"CONDITION_MET",
        "observed_at":"2026-11-27T12:00:00Z","evaluated_at":"2026-11-27T12:30:00Z",
        "result":{"evaluation":{"metric":"closed_bar_threshold"},"threshold_condition_met":True},
        "evidence_refs":[]}
    report=evaluator.persist_evaluated_outcomes(candidates=[candidate],ledger_root=tmp_path)
    assert report["status"] == "PERSISTED_IMMUTABLY"
    assert calls[0][1]["forecast_id"] == "fc1"
    assert calls[0][1]["result"] == candidate["result"]


def test_persistence_bridge_rejects_incomplete_candidate(tmp_path):
    with pytest.raises(ValueError):
        evaluator.persist_evaluated_outcomes(candidates=[{"forecast_id":"fc1"}],ledger_root=tmp_path)

def test_evaluator_reports_range_excursion_from_eligible_closed_bars(monkeypatch, tmp_path):
    forecast={"record_type":"FORECAST","instrument":"XAUUSD","forecast_id":"exc1",
      "issued_at":"2026-11-27T09:00:00Z","information_cutoff":"2026-11-27T08:59:00Z",
      "horizon_start_at":"2026-11-27T09:00:00Z","horizon_end_at":"2026-11-27T11:00:00Z",
      "evaluation":{"timeframe":"H1","operator":"gte","threshold":2000}}
    bars=pd.DataFrame([
      {"time":pd.Timestamp("2026-11-27T09:00:00Z"),"available_at":pd.Timestamp("2026-11-27T10:00:00Z"),"close":2001,"high":2005,"low":1995},
      {"time":pd.Timestamp("2026-11-27T10:00:00Z"),"available_at":pd.Timestamp("2026-11-27T11:00:00Z"),"close":2002,"high":2010,"low":1990},
      {"time":pd.Timestamp("2026-11-27T11:00:00Z"),"available_at":pd.Timestamp("2026-11-27T12:00:00Z"),"close":2003,"high":2015,"low":1985},
    ])
    monkeypatch.setattr(evaluator,"list_forecasts",lambda root:[forecast])
    monkeypatch.setattr(evaluator,"load_outcomes",lambda root,fid:[])
    monkeypatch.setattr(evaluator,"_load_bars",lambda symbol,timeframe:bars)
    report=evaluator.evaluate_forecast_thresholds(symbol="XAUUSD",as_of="2026-11-27T11:00:00Z",ledger_root=tmp_path)
    candidate=report["evaluated_candidates"][0]
    assert candidate["result"]["observed_excursion"]["bars_count"] == 2
    assert candidate["result"]["observed_excursion"]["max_high"] == 2010
    assert candidate["result"]["observed_excursion"]["min_low"] == 1990
    assert candidate["result"]["observed_excursion"]["range_points"] == 20
