from market_intelligence.market_outlook_engine import build_market_outlook

def test_outlook_does_not_claim_probability():
    thesis={"schema_version":"market-thesis-synthesis/0.1.0","instrument":"X","as_of":"2026-01-01T00:00:00Z","thesis_hash":"abc","market_directional_bias":"BULLISH","evidence_quality_class":"LOW","timeframes":[{"timeframe":"H1","direction":"BULLISH","regime":"TREND"}]}
    result=build_market_outlook(thesis,[{"horizon":"short","timeframe":"H1"}])
    assert result["horizons"][0]["probability"] is None
    assert result["execution_authorized"] is False


from market_intelligence.offline_intelligence_cycle import _lineage_integrity_passed


def test_lineage_integrity_requires_all_verification_flags():
    assert _lineage_integrity_passed({"valid": True, "manifest_hash_valid": True, "files_valid": True})
    assert not _lineage_integrity_passed({"valid": True, "manifest_hash_valid": True, "files_valid": False})
    assert not _lineage_integrity_passed({"valid": True, "manifest_hash_valid": False, "files_valid": True})
    assert not _lineage_integrity_passed({"valid": False, "manifest_hash_valid": True, "files_valid": True})
    assert not _lineage_integrity_passed(None)
