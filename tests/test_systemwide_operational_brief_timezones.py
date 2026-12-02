from src.market_intelligence.systemwide_operational_brief import compile_systemwide_operational_brief

def test_equivalent_timezone_cutoffs_are_consistent():
    p={"instrument":"EURUSD","cutoff":"2026-12-02T10:00:00Z"}
    c={"instrument":"EURUSD","as_of":"2026-12-02T11:00:00+01:00","system_posture":"COHERENT"}
    result=compile_systemwide_operational_brief(perception=p,consciousness=c)
    assert result["system_posture"]=="COHERENT"

def test_different_instants_are_rejected():
    p={"instrument":"EURUSD","cutoff":"2026-12-02T10:00:00Z"}
    c={"instrument":"EURUSD","as_of":"2026-12-02T10:01:00Z","system_posture":"COHERENT"}
    import pytest
    with pytest.raises(ValueError,match="cutoff mismatch"):
        compile_systemwide_operational_brief(perception=p,consciousness=c)
