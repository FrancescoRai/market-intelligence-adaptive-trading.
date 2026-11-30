"""Cross-instrument opportunity comparison; descriptive and risk-review-only."""
from __future__ import annotations
import hashlib,json,math

def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def compare_opportunity_universe(*,assessments,as_of,correlation_matrix=None,max_review_candidates=3):
    if not isinstance(assessments,list):raise ValueError("assessments must be list")
    if isinstance(max_review_candidates,bool) or not isinstance(max_review_candidates,int) or max_review_candidates<1:raise ValueError("positive candidate limit required")
    cutoff=str(as_of);corr=correlation_matrix if isinstance(correlation_matrix,dict) else {}
    rows=[];rejections=[]
    for a in assessments:
        if not isinstance(a,dict):rejections.append({"reason":"ASSESSMENT_NOT_OBJECT"});continue
        if a.get("as_of")!=cutoff:rejections.append({"instrument":a.get("instrument"),"reason":"CUTOFF_MISMATCH"});continue
        for o in a.get("opportunities",[]):
            if not isinstance(o,dict):continue
            if o.get("classification") not in {"EXCEPTIONAL_CONTEXT","HIGH_QUALITY","ACCEPTABLE","WEAK"} or o.get("blockers") or o.get("conflicts"):continue
            score=o.get("score")
            if isinstance(score,bool) or not isinstance(score,(int,float)) or not math.isfinite(score):continue
            rows.append(dict(o))
    rows.sort(key=lambda x:(-float(x["score"]),str(x.get("instrument","")),str(x.get("opportunity_id",""))))
    chosen=[];blocked=[]
    def corrval(a,b):
        v=corr.get(a,{}).get(b) if isinstance(corr.get(a),dict) else None
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>1:return None
        return float(v)
    for row in rows:
        sym=row.get("instrument"); reject=None
        for prior in chosen:
            pc=corrval(sym,prior.get("instrument"))
            if pc is not None and abs(pc)>=0.85:
                reject={"reason":"HIGH_CORRELATION_REVIEW_CONCENTRATION","paired_instrument":prior.get("instrument"),"correlation":pc};break
        if reject:blocked.append({"opportunity_id":row.get("opportunity_id"),"instrument":sym,**reject});continue
        if len(chosen)<max_review_candidates:chosen.append(row)
        else:blocked.append({"opportunity_id":row.get("opportunity_id"),"instrument":sym,"reason":"REVIEW_CANDIDATE_CAP"})
    result={"schema_version":"opportunity-universe-comparison/0.1.0","as_of":cutoff,"candidate_count":len(rows),
      "selected_for_review":[{"opportunity_id":x.get("opportunity_id"),"instrument":x.get("instrument"),"score":x.get("score"),"scenario_id":x.get("scenario_id")} for x in chosen],
      "excluded_or_deferred":blocked+rejections,"selection_limit":max_review_candidates,
      "correlation_policy":"Optional caller-supplied PIT matrix; pairwise absolute correlation >=0.85 defers later-ranked candidate. Missing correlation is UNKNOWN, not zero.",
      "limitations":["Descriptive shortlist only; no portfolio exposure, sizing or risk admission is computed.","Correlation is an association measure, not causal inference.","No candidate is execution-authorized."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["comparison_hash"]=_hash(result);return result
