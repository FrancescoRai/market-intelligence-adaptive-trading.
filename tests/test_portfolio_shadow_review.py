from market_intelligence.portfolio_shadow_review import build_portfolio_opportunity_review

def packet(symbol,as_of,score):
 return {"instrument":symbol,"as_of":as_of,"opportunity_assessment":{"instrument":symbol,"as_of":as_of,"opportunities":[{"instrument":symbol,"scenario_id":"S1","opportunity_id":symbol+"-1","direction":"BULLISH","score":score,"classification":"ACCEPTABLE"}]}}

def test_review_integrates_packets_and_correlation():
 t="2026-11-30T12:00:00Z"
 r=build_portfolio_opportunity_review(shadow_packets=[packet("XAUUSD",t,90),packet("EURUSD",t,80)],as_of=t,correlation_matrix={"XAUUSD":{"EURUSD":.9}})
 assert r["selected"][0]["instrument"]=="XAUUSD"
 assert any(x["reason"]=="CORRELATED_CONCENTRATION_DEFER" for x in r["deferred"])
 assert r["live_trading_enabled"] is False

def test_future_packet_excluded():
 t="2026-11-30T12:00:00Z"
 r=build_portfolio_opportunity_review(shadow_packets=[packet("XAUUSD","2026-12-01T12:00:00Z",90)],as_of=t)
 assert not r["selected"]
 assert r["deferred"][0]["reason"]=="PACKET_FUTURE_CUTOFF"
