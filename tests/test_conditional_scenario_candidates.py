from market_intelligence.conditional_scenario_candidates import build_conditional_scenario_candidates

def test_candidates_ignore_future_feature_and_future_swing():
 cutoff="2025-01-02T00:00:00Z"
 ctx={"schema_version":"integrated-market-context/0.1.0","as_of":cutoff,"instrument":"EURUSD","timeframes":{"H1":{"features":[{"available_at":"2025-01-01T23:00:00Z","time":"2025-01-01T22:00:00Z","regime":"TREND","close":1.0},{"available_at":"2025-01-02T01:00:00Z","time":"2025-01-02T00:00:00Z","regime":"TREND","close":1.2}],"confirmed_swings":[{"event_type":"SWING_HIGH","price":1.1,"pivot_time":"2025-01-01T19:00:00Z","available_at":"2025-01-01T20:00:00Z"},{"event_type":"SWING_HIGH","price":1.5,"pivot_time":"2025-01-02T00:30:00Z","available_at":"2025-01-02T01:00:00Z"}]}}}
 out=build_conditional_scenario_candidates(ctx,as_of=cutoff)
 assert all(c["evidence"][0]["close"]==1.0 for c in out["candidates"])
 assert all(c["trigger"].get("level")!=1.5 for c in out["candidates"])

def test_candidate_has_expiry_and_structural_invalidation():
 ctx={"schema_version":"integrated-market-context/0.1.0","as_of":"2025-01-02T00:00:00Z","instrument":"EURUSD","timeframes":{"H1":{"features":[{"available_at":"2025-01-01T23:00:00Z","time":"2025-01-01T22:00:00Z","regime":"TREND","close":1.0}],"confirmed_swings":[{"event_type":"SWING_HIGH","price":1.1,"pivot_time":"2025-01-01T19:45:00Z","available_at":"2025-01-01T20:00:00Z"},{"event_type":"SWING_LOW","price":.9,"pivot_time":"2025-01-01T20:15:00Z","available_at":"2025-01-01T20:30:00Z"}]}}}
 out=build_conditional_scenario_candidates(ctx,as_of=ctx["as_of"])
 assert all(x["expiry"]["bars"]==20 for x in out["candidates"])
 bull=next(x for x in out["candidates"] if x["direction"]=="BULLISH")
 assert bull["invalidation"]["condition"]=="close_below" and bull["invalidation"]["level"]==.9

 
def test_scenario_candidates_expose_quant_confluence_without_probability():
 ctx={"schema_version":"integrated-market-context/0.1.0","as_of":"2025-01-02T00:00:00Z","instrument":"EURUSD","timeframes":{"H1":{"features":[{"available_at":"2025-01-01T23:00:00Z","time":"2025-01-01T22:00:00Z","regime":"TREND","close":1.0,"close_vs_ema_20":0.01,"close_vs_ema_50":0.02,"macd_histogram":0.001,"close_vs_rolling_vwap_20":0.01}],"confirmed_swings":[{"event_type":"SWING_HIGH","price":1.1,"pivot_time":"2025-01-01T19:45:00Z","available_at":"2025-01-01T20:00:00Z"},{"event_type":"SWING_LOW","price":.9,"pivot_time":"2025-01-01T20:15:00Z","available_at":"2025-01-01T20:30:00Z"}]}}}
 out=build_conditional_scenario_candidates(ctx,as_of=ctx["as_of"])
 bull=next(x for x in out["candidates"] if x["direction"]=="BULLISH")
 fusion=next(x for x in bull["evidence"] if "quantitative_confluence" in x)
 assert fusion["quantitative_confluence"]["scenario_alignment"]=="SUPPORTIVE"
 assert fusion["quantitative_confluence"]["not_probability"] is True
 assert bull["probability"] is None


def test_scenario_generator_rejects_bar_time_after_source_availability():
 context={"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD","as_of":"2026-11-28T12:00:00Z","timeframes":{"H1":{"features":[
  {"time":"2026-11-28T10:00:00Z","available_at":"2026-11-28T11:00:00Z","close":1.1,"regime":"RANGE","close_vs_ema_20":0.1},
  {"time":"2026-11-28T12:00:00Z","available_at":"2026-11-28T11:00:00Z","close":1.9,"regime":"RANGE","close_vs_ema_20":0.9},
 ]}}}
 result=build_conditional_scenario_candidates(context,as_of="2026-11-28T12:00:00Z")
 assert result["candidate_count"]==1
 assert all(item["evidence"][0]["close"]==1.1 for item in result["candidates"])
 assert all(item["evidence"][0]["bar_time"]=="2026-11-28T10:00:00Z" for item in result["candidates"])


def test_future_or_misordered_swing_pivot_does_not_enter_scenario_invalidation():
 ctx={"schema_version":"integrated-market-context/0.1.0","as_of":"2026-11-28T12:00:00Z","instrument":"EURUSD","timeframes":{"H1":{"features":[{"time":"2026-11-28T10:00:00Z","available_at":"2026-11-28T11:00:00Z","close":1.0,"regime":"TREND"}],"confirmed_swings":[
  {"event_type":"SWING_HIGH","price":1.1,"pivot_time":"2026-11-28T09:30:00Z","available_at":"2026-11-28T10:00:00Z"},
  {"event_type":"SWING_LOW","price":0.9,"pivot_time":"2026-11-28T11:30:00Z","available_at":"2026-11-28T11:00:00Z"}
 ]}}}
 result=build_conditional_scenario_candidates(ctx,as_of=ctx["as_of"])
 bull=next(item for item in result["candidates"] if item["direction"]=="BULLISH")
 assert bull["trigger"]["level"]==1.1
 assert bull["invalidation"] is None
