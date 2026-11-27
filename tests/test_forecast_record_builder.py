from market_intelligence.forecast_record_builder import draft_forecast_record

def test_builder_freezes_scenario_cutoff_and_rule():
    cutoff="2026-11-26T12:00:00Z"
    graph={"instrument":"EURUSD","timeframe":"H1","as_of":cutoff,"nodes":[
      {"node_id":"ev1","available_at":cutoff}]}
    scenario={"scenario_id":"s","hypothesis":"BULLISH","statement":"Breakout continuation",
      "trigger":"close above level","invalidation":"close below level"}
    evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
      "timeframe":"H1","field":"close","operator":"gt","threshold":1.1}
    rec=draft_forecast_record(instrument="EURUSD",timeframe="H1",model_version="review-v1",
      scenario=scenario,information_cutoff=cutoff,issued_at=cutoff,horizon_start_at=cutoff,
      horizon_end_at="2026-11-26T13:00:00Z",evaluation=evaluation,evidence_graph=graph)
    assert rec["record_type"]=="FORECAST"
    assert rec["scenario"]==scenario
    assert rec["evidence_refs"][0]["evidence_id"]=="ev1"
    assert rec["forecast_id"].startswith("fc_")


def test_builder_rejects_naive_graph_availability():
    import pytest
    cutoff="2026-11-26T12:00:00Z"
    graph={"as_of":cutoff,"nodes":[{"node_id":"ev1","available_at":"2026-11-26T11:00:00"}]}
    scenario={"scenario_id":"s","hypothesis":"BULLISH","statement":"Breakout continuation","trigger":"close above level","invalidation":"close below level"}
    evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.1}
    with pytest.raises(ValueError,match="timezone-aware"):
        draft_forecast_record(instrument="EURUSD",timeframe="H1",model_version="review-v1",scenario=scenario,information_cutoff=cutoff,issued_at=cutoff,horizon_start_at=cutoff,horizon_end_at="2026-11-26T13:00:00Z",evaluation=evaluation,evidence_graph=graph)


def test_builder_rejects_noncanonical_scenario_values():
    import pytest
    cutoff="2026-11-26T12:00:00Z"
    graph={"as_of":cutoff,"nodes":[{"node_id":"ev1","available_at":cutoff}]}
    scenario={"scenario_id":"s","hypothesis":"BULLISH","statement":"Breakout continuation","trigger":float("nan"),"invalidation":"close below level"}
    evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.1}
    with pytest.raises(ValueError,match="finite canonical JSON"):
        draft_forecast_record(instrument="EURUSD",timeframe="H1",model_version="review-v1",scenario=scenario,information_cutoff=cutoff,issued_at=cutoff,horizon_start_at=cutoff,horizon_end_at="2026-11-26T13:00:00Z",evaluation=evaluation,evidence_graph=graph)
