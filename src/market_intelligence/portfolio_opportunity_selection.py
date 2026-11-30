"""Portfolio-aware opportunity shortlist. Deterministic, cutoff-scoped, advisory only."""
from __future__ import annotations
import hashlib, json, math

def _hash(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def select_portfolio_opportunities(*, assessments, as_of, correlation_matrix=None,
    max_candidates=3, max_per_instrument=1, instrument_exposure=None,
    exposure_limits=None, defer_unknown_correlation=False, correlation_threshold=0.85):
    """Select a review shortlist subject to transparent portfolio constraints.

    Scores are descriptive rankings only. Exposure figures must be caller supplied
    and PIT; missing exposure is not assumed to be zero when limits are configured.
    """
    if not isinstance(assessments,list): raise ValueError("assessments must be list")
    for n,v in (("max_candidates",max_candidates),("max_per_instrument",max_per_instrument)):
        if isinstance(v,bool) or not isinstance(v,int) or v<1: raise ValueError(n+" must be positive integer")
    if isinstance(correlation_threshold,bool) or not isinstance(correlation_threshold,(int,float)) or not math.isfinite(correlation_threshold) or not 0<=correlation_threshold<=1: raise ValueError("invalid correlation threshold")
    exposures=instrument_exposure if isinstance(instrument_exposure,dict) else {}
    limits=exposure_limits if isinstance(exposure_limits,dict) else {}
    corr=correlation_matrix if isinstance(correlation_matrix,dict) else {}
    rows=[]; excluded=[]
    for assessment in assessments:
        if not isinstance(assessment,dict) or assessment.get("as_of")!=str(as_of):
            excluded.append({"instrument":assessment.get("instrument") if isinstance(assessment,dict) else None,"reason":"ASSESSMENT_CUTOFF_MISMATCH_OR_INVALID"});continue
        for o in assessment.get("opportunities",[]):
            if not isinstance(o,dict):continue
            if o.get("blockers") or o.get("conflicts") or o.get("classification") not in {"EXCEPTIONAL_CONTEXT","HIGH_QUALITY","ACCEPTABLE","WEAK"}:
                excluded.append({"instrument":o.get("instrument",assessment.get("instrument")),"opportunity_id":o.get("opportunity_id"),"reason":"ASSESSMENT_NOT_ELIGIBLE"});continue
            score=o.get("score")
            if isinstance(score,bool) or not isinstance(score,(int,float)) or not math.isfinite(score):
                excluded.append({"instrument":assessment.get("instrument"),"opportunity_id":o.get("opportunity_id"),"reason":"INVALID_SCORE"});continue
            row=dict(o);row.setdefault("instrument",assessment.get("instrument"));rows.append(row)
    rows.sort(key=lambda r:(-float(r["score"]),str(r.get("instrument","")),str(r.get("opportunity_id",""))))
    chosen=[];reasons=[];counts={}
    def correlation(a,b):
        x=corr.get(a,{}).get(b) if isinstance(corr.get(a),dict) else None
        if x is None and isinstance(corr.get(b),dict):x=corr[b].get(a)
        if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or abs(x)>1:return None
        return float(x)
    for row in rows:
        sym=row.get("instrument");why=None
        if not isinstance(sym,str) or not sym.strip():why="INSTRUMENT_IDENTITY_MISSING"
        elif counts.get(sym,0)>=max_per_instrument:why="INSTRUMENT_CANDIDATE_CAP"
        elif sym in limits:
            limit=limits[sym];used=exposures.get(sym)
            if isinstance(limit,bool) or not isinstance(limit,(int,float)) or not math.isfinite(limit) or limit<0:why="INVALID_EXPOSURE_LIMIT"
            elif isinstance(used,bool) or not isinstance(used,(int,float)) or not math.isfinite(used) or used<0:why="EXPOSURE_UNKNOWN_FAIL_CLOSED"
            elif used>=limit:why="EXPOSURE_LIMIT_REACHED"
        if not why:
            for prior in chosen:
                pc=correlation(sym,prior.get("instrument"))
                if pc is None and defer_unknown_correlation:why="CORRELATION_UNKNOWN_DEFER"
                elif pc is not None and abs(pc)>=correlation_threshold:why="CORRELATED_CONCENTRATION_DEFER"
                if why:break
        if not why and len(chosen)>=max_candidates:why="PORTFOLIO_REVIEW_CAP"
        if why:reasons.append({"instrument":sym,"opportunity_id":row.get("opportunity_id"),"reason":why});continue
        chosen.append(row);counts[sym]=counts.get(sym,0)+1
    result={"schema_version":"portfolio-opportunity-selection/0.1.0","as_of":str(as_of),
      "selected":[{"instrument":r.get("instrument"),"opportunity_id":r.get("opportunity_id"),"scenario_id":r.get("scenario_id"),"direction":r.get("direction"),"score":r.get("score"),"classification":r.get("classification")} for r in chosen],
      "selected_count":len(chosen),"candidate_count":len(rows),"deferred":reasons+excluded,
      "policy":{"max_candidates":max_candidates,"max_per_instrument":max_per_instrument,"correlation_threshold":correlation_threshold,"defer_unknown_correlation":bool(defer_unknown_correlation),"exposure_limits_applied":bool(limits)},
      "limitations":["Ranking scores are descriptive, not calibrated probabilities.","Exposure snapshots are caller supplied; missing configured exposure fails closed.","Correlation screening does not establish causal dependence.","Shortlist is not trade approval or sizing."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["selection_hash"]=_hash(result);return result
