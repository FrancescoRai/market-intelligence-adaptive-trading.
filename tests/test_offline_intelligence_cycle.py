from market_intelligence.market_outlook_engine import build_market_outlook

def test_outlook_does_not_claim_probability():
    thesis={"schema_version":"market-thesis-synthesis/0.1.0","instrument":"X","as_of":"2026-01-01T00:00:00Z","thesis_hash":"abc","market_directional_bias":"BULLISH","evidence_quality_class":"LOW","timeframes":[{"timeframe":"H1","direction":"BULLISH","regime":"TREND"}]}
    result=build_market_outlook(thesis,[{"horizon":"short","timeframe":"H1"}])
    assert result["horizons"][0]["probability"] is None
    assert result["execution_authorized"] is False


from market_intelligence.offline_intelligence_cycle import _lineage_integrity_passed,_prepare_offline_reasoner_inputs


def test_lineage_integrity_requires_all_verification_flags():
    assert _lineage_integrity_passed({"valid": True, "manifest_hash_valid": True, "files_valid": True})
    assert not _lineage_integrity_passed({"valid": True, "manifest_hash_valid": True, "files_valid": False})
    assert not _lineage_integrity_passed({"valid": True, "manifest_hash_valid": False, "files_valid": True})
    assert not _lineage_integrity_passed({"valid": False, "manifest_hash_valid": True, "files_valid": True})
    assert not _lineage_integrity_passed(None)

def test_offline_cycle_prepares_same_bounded_canonical_local_ai_contract():
 cutoff="2026-12-04T10:00:00Z"
 context={"schema_version":"integrated-market-context/0.1.0","instrument":"XAUUSD","as_of":cutoff,
  "status":"AVAILABLE","timeframes":{"M15":{"features":[{"time":"2026-12-04T09:45:00Z",
  "available_at":cutoff,"close":2650.0,"regime":"RANGE"}],"confirmed_swings":[]},
  "H1":{"features":[],"confirmed_swings":[]}}}
 compact,request=_prepare_offline_reasoner_inputs(symbol="XAUUSD",as_of=cutoff,context=context,
  thesis={"market_directional_bias":"NEUTRAL"},scenarios={"candidates":[]},global_context={},cross_domain={},
  learning_context={},outcome_review={},hypothesis_reasoning={},
  knowledge_retrieval={"status":"INDEXED","chunks":[{"evidence_id":"PDF-1","text":"rule"}]})
 assert compact["market_state"]["timeframes"]["M15"]["features"]
 assert "PDF-1" in request["evidence_ids"]
 assert request["observations_available"] is True
 assert "FINAL RESPONSE CONTRACT" in request["system_brief"]
