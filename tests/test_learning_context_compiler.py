from unittest.mock import patch
from market_intelligence.learning_context_compiler import build_learning_context

def forecast():
 return {"forecast_id":"f1","instrument":"EURUSD","record_type":"FORECAST","information_cutoff":"2026-11-25T10:00:00Z","issued_at":"2026-11-25T10:01:00Z","timeframe":"H1","methodology_versions":{"methodology":"CRT"}}

def test_cutoff_excludes_later_forecast_and_outcome():
 f=forecast(); o={"outcome_id":"o1","evaluated_at":"2026-11-25T12:00:00Z","outcome_status":"CONFIRMED","result":{"threshold_condition_met":True}}
 late=dict(f,forecast_id="f2",issued_at="2026-11-27T12:00:00Z",information_cutoff="2026-11-27T11:00:00Z")
 with patch("market_intelligence.learning_context_compiler.list_forecasts",return_value=[f,late]),patch("market_intelligence.learning_context_compiler.load_outcomes",side_effect=[[o],[]]):
  result=build_learning_context("ignored",instrument="EURUSD",as_of="2026-11-26T00:00:00Z")
 assert result["eligible_forecasts"]==1 and result["eligible_evaluations"]==1
 assert result["methodology_summary"][0]["descriptive_success_rate"]==1
 assert result["excluded_records"]==1

def test_no_trade_context_included():
 f=dict(forecast(),record_type="NO_TRADE",no_trade_reason="no confirmation",scenario=None)
 with patch("market_intelligence.learning_context_compiler.list_forecasts",return_value=[f]),patch("market_intelligence.learning_context_compiler.load_outcomes",return_value=[]):
  result=build_learning_context("ignored",instrument="EURUSD",as_of="2026-11-26T00:00:00Z")
 assert len(result["closed_no_trade_decisions"])==1
