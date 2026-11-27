from tempfile import TemporaryDirectory
from market_intelligence.runtime_decision_memory_bridge import persist_shadow_assessment

def test_persists_review_only_assessment():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-test-123","instrument":"EURUSD","selected_scenario_id":"SC-test","rationale":"Evidence alignment","decision_hash":"abc"}
    scenario={"bundle_hash":"sb","candidates":[]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        assert result["status"]=="RECORDED_AND_READ_BACK"
        assert result["record"]["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"
        assert result["record"]["authorization"]["status"]=="NOT_REQUESTED"

def test_persist_no_trade_assessment_and_idempotency():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"NO_TRADE","as_of":cutoff,"decision_id":"DEC-no-trade-456","instrument":"EURUSD","rationale":"No valid candidate","decision_hash":"def"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-x"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        first=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        second=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        assert first["record"]["decision_type"]=="NO_TRADE"
        assert second["status"]=="RECORDED_AND_READ_BACK"


def test_selected_decision_persists_matching_timeframe_forecast_refs():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-forecast-refs-123","instrument":"EURUSD","selected_scenario_id":"SC-test","rationale":"Selected scenario"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-test","timeframe":"H1"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    forecasts={"forecasts":[{"forecast_id":"FC-H1-a","timeframe":"H1"},{"forecast_id":"FC-M15-b","timeframe":"M15"}]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence,forecasts=forecasts)
        refs=result["record"]["forecast_refs"]
        assert refs==[{"forecast_id":"FC-H1-a"}]
