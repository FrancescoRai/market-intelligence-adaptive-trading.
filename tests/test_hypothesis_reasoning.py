"""Unexecuted focused tests for hypothesis comparison."""
from market_intelligence.hypothesis_reasoning import compare_hypotheses

def test_preserves_conflicting_and_unknown_evidence():
    graph={"instrument":"XAUUSD","as_of":"2026-01-01T12:00:00Z","nodes":[
      {"node_id":"a","source_collection":"structure_events","timeframe":"H1","available_at":"2026-01-01T10:00:00Z","payload":{"event_type":"BOS_UP"}},
      {"node_id":"b","source_collection":"structure_events","timeframe":"H1","available_at":"2026-01-01T11:00:00Z","payload":{"event_type":"BOS_DOWN"}}]}
    h=[{"hypothesis_id":"bull","statement":"Bullish continuation","predicates":[
      {"source_collection":"structure_events","field":"event_type","operator":"eq","value":"BOS_UP","timeframe":"H1","role":"SUPPORTS"},
      {"source_collection":"structure_events","field":"event_type","operator":"eq","value":"BOS_DOWN","timeframe":"H1","role":"CONTRADICTS"},
      {"source_collection":"fvg_interactions","field":"state","operator":"eq","value":"RECLAIM","timeframe":"H1","role":"SUPPORTS"}]}]
    result=compare_hypotheses(graph,h)
    assert result["hypotheses"][0]["status"]=="CONFLICTING_EVIDENCE"
    assert result["hypotheses"][0]["unknown_or_unobserved"]

def test_rejects_future_evidence():
    graph={"instrument":"X","as_of":"2026-01-01T12:00:00Z","nodes":[
      {"node_id":"f","source_collection":"x","available_at":"2026-01-01T13:00:00Z","payload":{}}]}
    try: compare_hypotheses(graph,[{"hypothesis_id":"h","predicates":[{"source_collection":"x","field":"y","operator":"eq","value":1,"role":"SUPPORTS"}]}])
    except ValueError: return
    assert False, "future evidence must fail closed"
