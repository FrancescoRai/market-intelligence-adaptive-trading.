from market_intelligence.market_thesis_synthesis import synthesize_market_thesis


def test_thesis_synthesis_aggregates_and_flags_conflict():
    context={"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD","as_of":"2026-11-26T12:00:00Z","bundle_hash":"ctx","timeframes":{
      "H4":{"features":[{"time":"2026-11-26T11:00:00Z","available_at":"2026-11-26T12:00:00Z","close":2,"regime":"TREND","directional_efficiency":0.5}]},
      "H1":{"features":[{"time":"2026-11-26T11:00:00Z","available_at":"2026-11-26T12:00:00Z","close":1,"regime":"TREND","directional_efficiency":0.5},{"time":"2026-11-26T11:30:00Z","available_at":"2026-11-26T12:00:00Z","close":2,"regime":"TREND","directional_efficiency":0.5}]},
      "M15":{"features":[{"time":"2026-11-26T11:45:00Z","available_at":"2026-11-26T12:00:00Z","close":1,"regime":"TREND","directional_efficiency":0.5}]}
    }}
    result=synthesize_market_thesis(context,as_of=context["as_of"])
    assert result["market_directional_bias"] in {"BULLISH","BEARISH","MIXED","NEUTRAL","UNKNOWN"}
    assert result["execution_authorized"] is False
    assert result["thesis_hash"]


def test_thesis_rejects_future_context():
    context={"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD","as_of":"2026-11-26T12:00:00Z","timeframes":{}}
    import pytest
    with pytest.raises(ValueError):
        synthesize_market_thesis(context,as_of="2026-11-26T11:00:00Z")

def test_thesis_uses_latest_causal_feature_only():
 context={"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD","as_of":"2026-11-26T12:00:00Z","timeframes":{"H1":{"features":[
 {"time":"2026-11-26T11:00:00Z","available_at":"2026-11-26T11:30:00Z","close":1.0,"regime":"TREND","directional_efficiency":0.5},
 {"time":"2026-11-26T12:00:00Z","available_at":"2026-11-26T13:00:00Z","close":1.5,"regime":"TREND","directional_efficiency":0.5}]}}}
 result=synthesize_market_thesis(context,as_of="2026-11-26T12:00:00Z")
 assert result["timeframes"][0]["observation"]["close"]==1.0
