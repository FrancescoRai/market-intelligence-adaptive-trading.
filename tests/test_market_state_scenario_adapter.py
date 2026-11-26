import pytest
from market_intelligence.market_state_scenario_adapter import evaluate_market_state_scenarios


def _snapshot():
    return {"instrument":"XAUUSD","as_of":"2026-11-24T10:00:00Z","evidence_graph":{
        "instrument":"XAUUSD","timeframe":"M15","as_of":"2026-11-24T10:00:00Z",
        "source_coverage":{"structure_events":{"eligible_rows":1}},
        "nodes":[{"node_id":"n1","instrument":"XAUUSD","timeframe":"M15","source_collection":"structure_events","available_at":"2026-11-24T09:45:00Z","payload":{"event_class":"BULLISH_BREAK"}}],
    }}


def _scenario():
    return {"scenario_id":"s1","hypothesis":"BULLISH","timeframe":"M15","required_sources":["structure_events"],
      "triggers":[{"source_collection":"structure_events","field":"payload.event_class","operator":"eq","value":"BULLISH_BREAK"}],"invalidations":[]}


def test_adapter_evaluates_snapshot_graph_and_never_authorizes_execution():
    result=evaluate_market_state_scenarios(_snapshot(),[_scenario()])
    assert result["scenarios"][0]["status"]=="ACTIVE"
    assert result["execution_authorized"] is False


def test_adapter_rejects_snapshot_graph_cutoff_mismatch():
    snapshot=_snapshot(); snapshot["evidence_graph"]["as_of"]="2026-11-24T10:01:00Z"
    with pytest.raises(ValueError,match="newer than snapshot cutoff"):
        evaluate_market_state_scenarios(snapshot,[_scenario()])


def test_adapter_rejects_instrument_mismatch():
    snapshot=_snapshot(); snapshot["evidence_graph"]["instrument"]="EURUSD"
    with pytest.raises(ValueError,match="instrument mismatch"):
        evaluate_market_state_scenarios(snapshot,[_scenario()])

def test_adapter_requires_timezone_aware_snapshot_cutoff():
    snapshot=_snapshot()
    snapshot["as_of"]="2026-11-24T10:00:00"
    with pytest.raises(ValueError,match="requires timezone"):
        evaluate_market_state_scenarios(snapshot,[_scenario()])


def test_adapter_rejects_empty_or_nonstring_instrument():
    snapshot=_snapshot()
    snapshot["instrument"]=""
    with pytest.raises(ValueError,match="instrument is required"):
        evaluate_market_state_scenarios(snapshot,[_scenario()])


def test_adapter_rejects_graph_cutoff_without_timezone():
    snapshot=_snapshot()
    snapshot["evidence_graph"]["as_of"]="2026-11-24T10:00:00"
    with pytest.raises(ValueError,match="requires timezone"):
        evaluate_market_state_scenarios(snapshot,[_scenario()])
