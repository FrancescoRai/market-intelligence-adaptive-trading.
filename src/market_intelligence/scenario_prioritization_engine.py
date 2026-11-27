"""Scenario consistency and prioritization engine: transparent, non-probabilistic."""
from __future__ import annotations
import hashlib,json

def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def prioritize_scenarios(candidates:dict,evidence:dict,thesis:dict|None=None,*,as_of:str|None=None):
    if candidates.get("schema_version")!="conditional-scenarios/0.1.0":raise ValueError("scenario schema unsupported")
    if evidence.get("schema_version")!="market-evidence/0.1.0":raise ValueError("evidence schema unsupported")
    cutoff=as_of or evidence.get("as_of")
    if not cutoff:raise ValueError("cutoff required")
    if candidates.get("as_of")>cutoff or evidence.get("as_of")>cutoff:raise ValueError("source bundle exceeds cutoff")
    bias=evidence.get("directional_bias","UNKNOWN");score=evidence.get("directional_evidence_score",0)
    timeframes=evidence.get("timeframes",[])
    avail=[x for x in timeframes if x.get("status")=="AVAILABLE"]
    conflicts=sum(bool(x.get("factor_conflict")) for x in avail)
    aligned=sum(1 for x in avail if x.get("score",0)*score>0)
    coverage=len(avail)
    out=[]
    for s in candidates.get("candidates",[]):
        direction=s.get("direction","UNKNOWN")
        reasons=[]; rank_score=0
        if direction==bias and bias in {"BULLISH","BEARISH"}:
            rank_score+=40;reasons.append("AGGREGATE_EVIDENCE_DIRECTION_MATCH")
        elif direction in {"BULLISH","BEARISH"} and bias in {"BULLISH","BEARISH"}:
            rank_score-=30;reasons.append("AGGREGATE_EVIDENCE_DIRECTION_OPPOSES")
        elif direction=="NEUTRAL":
            rank_score+=10;reasons.append("NEUTRAL_WAIT_SCENARIO")
        else: reasons.append("DIRECTIONAL_EVIDENCE_UNCLEAR")
        if coverage>=3:
            rank_score+=min(20,coverage*4);reasons.append("MULTI_TIMEFRAME_COVERAGE")
        else: reasons.append("LOW_TIMEFRAME_COVERAGE")
        if coverage and aligned/coverage>=0.7:
            rank_score+=15;reasons.append("TIMEFRAME_ALIGNMENT")
        elif coverage and aligned/coverage<0.4:
            rank_score-=10;reasons.append("TIMEFRAME_DISAGREEMENT")
        if conflicts:
            rank_score-=min(15,conflicts*5);reasons.append("INTRA_TIMEFRAME_CONFLICT_PENALTY")
        regime=s.get("regime","UNKNOWN")
        if regime in {"TRANSITION","UNKNOWN","COMPRESSION"}:
            rank_score-=5;reasons.append("AMBIGUOUS_OR_COMPRESSED_REGIME")
        if s.get("status")!="CONDITIONAL_ONLY":
            reasons.append("CANDIDATE_STATUS_NOT_CONDITIONAL_ONLY")
        out.append({"scenario_id":s.get("scenario_id"),"direction":direction,"scenario_type":s.get("scenario_type"),"status":s.get("status"),"rank_score":rank_score,"prioritization_reasons":reasons,"priority_class":"HIGHER_REVIEW_PRIORITY" if rank_score>=45 else "MID_REVIEW_PRIORITY" if rank_score>=15 else "LOW_REVIEW_PRIORITY","probability":None,"execution_authorized":False})
    out.sort(key=lambda x:(-x["rank_score"],str(x["scenario_id"])))
    result={"schema_version":"scenario-prioritization/0.1.0","instrument":candidates.get("instrument"),"as_of":cutoff,"source_candidate_hash":candidates.get("bundle_hash"),"source_evidence_hash":evidence.get("evidence_hash"),"thesis_ref":thesis.get("thesis_hash") if isinstance(thesis,dict) else None,"aggregate_bias":bias,"aggregate_score":score,"coverage":coverage,"alignment_count":aligned,"conflict_count":conflicts,"ranked_scenarios":out,"limitations":["Ranking is deterministic triage for analyst review, not probability, expected return, or trade advice.","Simple directional alignment can overvalue correlated or redundant evidence.","Scenario triggers and invalidations are not independently validated here."],"execution_authorized":False,"order_submission_allowed":False}
    result["prioritization_hash"]=_hash(result);return result
