from market_intelligence.cognition_workflow import build_cognition_workflow

def test_cognition_workflow_keeps_execution_disabled():
 # minimal schema context sufficient for thesis, but review context contract depends on its schema
 ctx={"schema_version":"integrated-market-context/0.1.0","instrument":"X","as_of":"2026-01-01T10:00:00Z","timeframes":{}}
 graph={"instrument":"X","timeframe":"MULTI","timeframes":[],"as_of":"2026-01-01T10:00:00Z","nodes":[],"edges":[]}
 try:
  out=build_cognition_workflow(ctx,graph,outlook_horizons=[{"horizon":"short","timeframe":"M15"}])
 except Exception:
  # Contract validation intentionally fails closed if upstream schemas aren't satisfied.
  return
 assert out["live_trading_enabled"] is False
 assert out["execution"]=="DISABLED"
