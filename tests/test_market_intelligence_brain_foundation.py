from market_intelligence.horizon_coverage import build_horizon_coverage
from market_intelligence.cross_domain_relationships import build_cross_domain_relations
from market_intelligence.local_reasoner_contract import build_reasoner_request, validate_reasoner_response


def test_horizon_coverage_explicit_partial():
    result=build_horizon_coverage(instrument="XAUUSD",as_of="2026-11-27T12:00:00Z",
      timeframe_status={"D1":{"status":"AVAILABLE"},"W1":{"status":"NOT_AVAILABLE"}})
    assert result["horizons"]["daily"]["status"]=="AVAILABLE"
    assert result["horizons"]["strategic"]["status"]=="PARTIAL"


def test_cross_domain_relationship_requires_explicit_source_record():
    context={"domains":{"rates":{"records":[{"available_at":"2026-11-27T11:00:00Z",
      "observed_at":"2026-11-27T11:00:00Z","source":"source","observation_id":"x",
      "values":{"relationship":{"relation_id":"r1","left":"real yields","right":"gold",
       "direction":"INVERSE","basis":"provider-reported"}}}]}}}
    result=build_cross_domain_relations(context,as_of="2026-11-27T12:00:00Z")
    assert len(result["observations"])==1
    assert result["observations"][0]["interpretation"]=="SOURCE_REPORTED_RELATIONSHIP_NOT_CAUSAL"


def test_reasoner_response_reference_validation_and_scenario_invalidation():
    request=build_reasoner_request(instrument="XAUUSD",as_of="2026-11-27T12:00:00Z",context_packet={})
    assert request["request"]["execution_authorized"] is False
    response={"claims":[{"classification":"OBSERVATION","evidence_ids":["e1"]}],
      "scenarios":[{"trigger":"break","invalidation":"reclaim"}]}
    assert validate_reasoner_response(response,evidence_ids={"e1"})["valid"]
    response["claims"][0]["evidence_ids"]=["unknown"]
    assert not validate_reasoner_response(response,evidence_ids={"e1"})["valid"]
