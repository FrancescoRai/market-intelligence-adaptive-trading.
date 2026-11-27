import pytest
from src.market_intelligence.frozen_forecast_archive import freeze_forecast,persist_frozen_forecast
def sample():
 return freeze_forecast(instrument="XAUUSD",issued_at="2026-11-27T10:00:00+01:00",information_cutoff="2026-11-27T09:55:00+01:00",horizons=[{"name":"daily"}],scenarios=[{"id":"base"}])
def test_freeze_stable_and_persist(tmp_path):
 p=sample();assert p["forecast_id"]==sample()["forecast_id"]
 assert persist_frozen_forecast(tmp_path,p)["status"]=="PERSISTED_IMMUTABLE"
 assert persist_frozen_forecast(tmp_path,p)["status"]=="ALREADY_EXISTS"
def test_reject_cutoff_after_issue():
 with pytest.raises(ValueError):freeze_forecast(instrument="X",issued_at="2026-11-27T10:00:00+01:00",information_cutoff="2026-11-27T10:01:00+01:00",horizons=[{"name":"D"}],scenarios=[])
def test_no_trade_reason_required():
 with pytest.raises(ValueError):freeze_forecast(instrument="X",issued_at="2026-11-27T10:00:00+01:00",information_cutoff="2026-11-27T09:00:00+01:00",horizons=[{"name":"D"}],scenarios=[],no_trade=True)
