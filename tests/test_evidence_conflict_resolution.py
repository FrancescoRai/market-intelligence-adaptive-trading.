from market_intelligence.evidence_conflict_resolution import resolve_evidence_conflicts


def rec(source, score, methodology="PA", stamp="2026-11-27T10:00:00Z", **kw):
    return {"source":source,"score":score,"methodology":methodology,"available_at":stamp,**kw}


def test_balances_repeated_source_records_and_surfaces_conflict():
    rows=[rec("srcA",.8),rec("srcA",.8),rec("srcB",-.6,"WYCKOFF")]
    out=resolve_evidence_conflicts(rows,as_of="2026-11-27T12:00:00Z")
    assert out["state"]=="CONFLICTING"
    assert out["source_count"]==2
    assert out["source_scores"]["srcA"]==.8
    assert out["source_vote_counts"]=={"BULLISH":1,"BEARISH":1}
    assert out["execution_authorized"] is False


def test_cutoff_and_non_directional_exclusion():
    rows=[rec("future",.9,stamp="2026-11-27T13:00:00Z"),
          rec("context",.5,directional=False),rec("ok",.4)]
    out=resolve_evidence_conflicts(rows,as_of="2026-11-27T12:00:00Z")
    assert out["excluded_future_count"]==1
    assert out["non_directional_count"]==1
    assert out["directional_evidence_count"]==1
    assert out["state"]=="BULLISH_CONSENSUS"


def test_malformed_and_duplicate_evidence_are_reported():
    rows=[rec("s",1,evidence_id="x"),rec("s",.4,evidence_id="x"),
          rec("bad",2),{"source":"missing","score":.2}]
    out=resolve_evidence_conflicts(rows,as_of="2026-11-27T12:00:00Z")
    assert len(out["invalid_records"])==3
    assert out["directional_evidence_count"]==1


def test_no_directional_evidence_is_explicit():
    out=resolve_evidence_conflicts([rec("n",0)],as_of="2026-11-27T12:00:00Z")
    assert out["state"]=="NO_DIRECTIONAL_EVIDENCE"
    assert out["source_count"]==0
