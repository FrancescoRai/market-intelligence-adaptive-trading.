"""Explicit-calendar gap classification; no implicit broker session assumptions."""
from __future__ import annotations
from datetime import datetime

class GapClassificationError(ValueError): pass

def classify_gaps(gaps, *, expected_closed_intervals=(), expected_open_timestamps=()):
    """Classify gap records only against user/provider-supplied calendar evidence.

    Intervals are [start,end) ISO UTC-aware timestamps. Without supplied evidence,
    classification remains UNKNOWN rather than asserting missing bars.
    """
    def parse(v):
        try: d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
        except ValueError as exc: raise GapClassificationError("invalid interval timestamp") from exc
        if d.tzinfo is None or d.utcoffset() is None: raise GapClassificationError("timestamps must be timezone-aware")
        return d
    intervals=[]
    for pair in expected_closed_intervals:
        if not isinstance(pair,(tuple,list)) or len(pair)!=2: raise GapClassificationError("closed interval must be pair")
        a,b=map(parse,pair)
        if b<=a: raise GapClassificationError("closed interval end must follow start")
        intervals.append((a,b))
    expected={parse(x) for x in expected_open_timestamps}
    result=[]
    for gap in gaps:
        if not isinstance(gap,dict) or "from" not in gap or "to" not in gap: raise GapClassificationError("gap requires from/to")
        a,b=map(parse,(gap["from"],gap["to"]))
        has_expected=any(a < t <= b for t in expected)
        closed=any(a < end and b > start for start,end in intervals)
        status="UNEXPECTED_CANDIDATE" if has_expected else ("EXPECTED_CLOSED_OVERLAP" if closed else "UNKNOWN")
        result.append({**gap,"calendar_classification":status,"calendar_evidence":"EXPLICIT_INPUT" if status!="UNKNOWN" else "NONE"})
    return result
