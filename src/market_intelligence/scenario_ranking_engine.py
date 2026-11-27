"""Deterministic scenario ranking and comparison (non-probabilistic).

Ranks conditional scenario hypotheses using explicit evidence quality and alignment
features. Ranking is descriptive, not a prediction or trade/execution instruction.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA="scenario-ranking/0.1.0"

def _utc(v):
    dt=datetime.fromisoformat(str(v).replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def _hash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def _num(v):
    if isinstance(v,bool) or v is None:return None
    try:n=float(v)
    except (TypeError,ValueError):return None
    return n if math.isfinite(n) else None

def rank_conditional_scenarios(bundle, *, as_of, evidence_by_timeframe=None):
    """Rank candidates, with optional timeframe evidence keyed by timeframe.

    Evidence values can be score in [-1,1] plus optional available_at. Future
    evidence is excluded. Scores reward alignment and completeness and penalize
    unresolved cross-factor conflicts; they are not calibrated likelihoods.
    """
    cutoff=_utc(as_of)
    if not isinstance(bundle,dict) or bundle.get("schema_version")!="conditional-scenarios/0.1.0":
        raise ValueError("unsupported scenario bundle")
    if _utc(bundle.get("as_of"))>cutoff: raise ValueError("bundle exceeds cutoff")
    evidence_by_timeframe=evidence_by_timeframe or {}
    causal={}
    for tf,item in evidence_by_timeframe.items():
        if not isinstance(item,dict):continue
        score=_num(item.get("score"))
        if score is None or score < -1 or score > 1:continue
        stamp=item.get("available_at")
        if stamp:
            try:
                if _utc(stamp)>cutoff:continue
            except Exception:continue
        causal[str(tf)]=score
    scored=[]
    for candidate in bundle.get("candidates",[]):
        if not isinstance(candidate,dict):continue
        direction=candidate.get("direction")
        sign=1 if direction=="BULLISH" else -1 if direction=="BEARISH" else 0
        tf=str(candidate.get("timeframe",""))
        tf_score=causal.get(tf)
        tf_alignment=(sign*tf_score) if sign and tf_score is not None else None
        evidence=candidate.get("evidence") or []
        quant=None
        for ev in evidence:
            q=ev.get("quantitative_confluence") if isinstance(ev,dict) else None
            if q:quant=q
        alignment_label=quant.get("scenario_alignment") if isinstance(quant,dict) else None
        # Transparent bounded components, explicitly descriptive.
        structural=20 if candidate.get("trigger") and candidate.get("scenario_type") else 0
        invalidation=15 if candidate.get("invalidation") else 0
        causal_quality=15 if evidence and all(isinstance(e,dict) for e in evidence) else 0
        quant_score=10 if alignment_label=="SUPPORTIVE" else -5 if alignment_label=="CONFLICTING" else 0
        tf_score_component=10*tf_alignment if tf_alignment is not None else 0
        tf_conflict_penalty=-10 if tf_alignment is not None and tf_alignment < -0.25 else 0
        neutral_penalty=0 if sign else 5
        total=max(0,min(100,structural+invalidation+causal_quality+quant_score+tf_score_component+tf_conflict_penalty-neutral_penalty))
        details={"structural_definition":structural,"invalidation_completeness":invalidation,
          "evidence_quality":causal_quality,"quantitative_alignment":quant_score,
          "timeframe_alignment":tf_score_component,"timeframe_conflict_penalty":tf_conflict_penalty,
          "neutral_scenario_adjustment":neutral_penalty}
        scored.append({"scenario_id":candidate.get("scenario_id"),"direction":direction,
          "timeframe":tf,"scenario_type":candidate.get("scenario_type"),
          "ranking_score":round(total,4),"ranking_components":details,
          "quantitative_alignment":alignment_label,"timeframe_evidence_score":tf_score,
          "timeframe_alignment":tf_alignment,"status":candidate.get("status"),
          "invalidation_present":bool(candidate.get("invalidation")),
          "probability":None,"candidate":candidate})
    scored.sort(key=lambda x:(-x["ranking_score"],str(x["scenario_id"])))
    result={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"candidate_count":len(scored),
      "ranked_candidates":scored,"ranking_method":"BOUNDED_TRANSPARENT_COMPONENTS",
      "interpretation":"DESCRIPTIVE_RANKING_NOT_PROBABILITY",
      "limitations":["Scores are heuristic and not calibrated probabilities or expected returns.",
      "Ranking is not a trading decision and does not imply scenario activation.",
      "Optional timeframe evidence is cutoff-filtered and supplied by upstream engines."],
      "execution_authorized":False,"order_submission_allowed":False}
    result["ranking_hash"]=_hash(result)
    return result
