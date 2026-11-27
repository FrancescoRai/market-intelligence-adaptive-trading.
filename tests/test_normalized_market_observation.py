import pytest
from market_intelligence.normalized_market_observation import normalize_observation,visible_observations,deduplicate_observations
def test_normalize_and_visibility():
 x=normalize_observation(source="fixture",instrument="EURUSD",timeframe="M15",observed_at="2026-01-01T00:00:00Z",available_at="2026-01-01T00:00:01Z",kind="OHLC",values={"open":1.1,"high":1.2,"low":1.0,"close":1.15})
 assert x["observation_id"]
 assert len(visible_observations([x],"2026-01-01T00:00:02Z"))==1
 assert not visible_observations([x],"2026-01-01T00:00:00Z")
def test_invalid_ohlc_and_naive_time():
 with pytest.raises(ValueError):normalize_observation(source="x",instrument="x",timeframe="M1",observed_at="2026-01-01",available_at="2026-01-01",kind="OHLC",values={"open":1,"high":0,"low":1,"close":1})
 with pytest.raises(ValueError):normalize_observation(source="x",instrument="x",timeframe="M1",observed_at="2026-01-01T00:00:00",available_at="2026-01-01T00:00:00Z",kind="OTHER",values={"v":1})
def test_dedupe():
 x={"observation_id":"a"};assert deduplicate_observations([x,x])==[x]
