"""Cross-source directional conflict resolver.

Consumes normalized evidence records (not raw strategy signals), applies cutoff
eligibility, bounds source influence, and describes disagreement transparently.
It emits neither probabilities nor trade permissions.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA = "evidence-conflict-resolution/0.1.0"


def _utc(value):
    dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)


def _finite(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        v=float(value)
    except (TypeError,ValueError):
        return None
    return v if math.isfinite(v) else None


def _hash(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def resolve_evidence_conflicts(records, *, as_of):
    """Resolve normalized evidence at cutoff.

    Each record must contain source, available_at, and score in [-1,1].
    Optional: methodology, timeframe, evidence_id, directional (default True).
    Non-directional records are retained as context but excluded from voting.
    """
    cutoff=_utc(as_of)
    if not isinstance(records,(list,tuple)):
        raise ValueError("records must be a list")
    eligible=[];excluded=[];invalid=[]
    seen=set()
    for idx,record in enumerate(records):
        if not isinstance(record,dict):
            invalid.append({"index":idx,"reason":"NOT_MAPPING"});continue
        source=str(record.get("source") or "").strip()
        score=_finite(record.get("score"))
        stamp=record.get("available_at")
        if not source or score is None or not stamp:
            invalid.append({"index":idx,"reason":"REQUIRED_FIELDS_INVALID"});continue
        if score < -1 or score > 1:
            invalid.append({"index":idx,"reason":"SCORE_OUT_OF_RANGE"});continue
        try: available=_utc(stamp)
        except Exception:
            invalid.append({"index":idx,"reason":"INVALID_TIMESTAMP"});continue
        if available>cutoff:
            excluded.append({"index":idx,"reason":"AFTER_CUTOFF"});continue
        eid=str(record.get("evidence_id") or f"{source}|{record.get('methodology','')}|{record.get('timeframe','')}|{available.isoformat()}")
        if eid in seen:
            invalid.append({"index":idx,"reason":"DUPLICATE_EVIDENCE_ID"});continue
        seen.add(eid)
        item={"evidence_id":eid,"source":source,"methodology":str(record.get("methodology") or "UNCLASSIFIED"),
              "timeframe":str(record.get("timeframe") or "UNSPECIFIED"),"score":score,
              "available_at":available.isoformat(),"directional":record.get("directional",True) is True}
        eligible.append(item)
    voters=[r for r in eligible if r["directional"] and r["score"]!=0]
    bullish=[r for r in voters if r["score"]>0];bearish=[r for r in voters if r["score"]<0]
    # Equal source cap: repeated evidence from one source cannot dominate simply
    # by emitting more records. Source contribution is the mean of its scores.
    grouped={}
    for r in voters:grouped.setdefault(r["source"],[]).append(r["score"])
    source_means={k:sum(v)/len(v) for k,v in sorted(grouped.items())}
    source_net=sum(source_means.values())/len(source_means) if source_means else 0.0
    source_counts={"BULLISH":sum(v>0 for v in source_means.values()),"BEARISH":sum(v<0 for v in source_means.values())}
    methodology_scores={}
    for r in voters:methodology_scores.setdefault(r["methodology"],[]).append(r["score"])
    method_means={k:sum(v)/len(v) for k,v in sorted(methodology_scores.items())}
    method_counts={"BULLISH":sum(v>0 for v in method_means.values()),"BEARISH":sum(v<0 for v in method_means.values())}
    total=len(source_means)
    conflict_ratio=min(source_counts.values())/max(1,total) if total else 0.0
    if not voters: state="NO_DIRECTIONAL_EVIDENCE"
    elif source_counts["BULLISH"] and source_counts["BEARISH"]: state="CONFLICTING"
    elif source_net>=0.20: state="BULLISH_CONSENSUS"
    elif source_net<=-0.20: state="BEARISH_CONSENSUS"
    else: state="WEAK_OR_MIXED"
    diversity=len(method_means)
    result={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"state":state,
      "source_balanced_score":max(-1.0,min(1.0,source_net)),"source_vote_counts":source_counts,
      "methodology_vote_counts":method_counts,"source_scores":source_means,
      "methodology_scores":method_means,"evidence_count":len(eligible),"directional_evidence_count":len(voters),
      "non_directional_count":sum(not r["directional"] for r in eligible),
      "source_count":total,"methodology_count":diversity,"conflict_ratio":conflict_ratio,
      "eligible_evidence":eligible,"excluded_future_count":len(excluded),"excluded":excluded,
      "invalid_records":invalid,"limitations":["Source-balanced score is descriptive, not predictive or probabilistic.",
      "Methodology labels are supplied by upstream adapters and are not independently validated.",
      "No risk approval, position sizing, entry, or execution authorization is generated."],
      "execution_authorized":False,"order_submission_allowed":False}
    result["resolver_hash"]=_hash(result)
    return result
