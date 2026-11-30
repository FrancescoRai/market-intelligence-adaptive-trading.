"""Integrated opportunity assessment over causal market/scenario/forecast packets.

Scores are transparent descriptive quality components, not probabilities, expected
returns, signals, or execution instructions. Missing/conflicting evidence fails closed.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA = "opportunity-assessment/0.1.0"
CLASSES = ((85,"EXCEPTIONAL_CONTEXT"),(70,"HIGH_QUALITY"),(55,"ACCEPTABLE"),(35,"WEAK"))
BLOCKED_STATES = {"INVALIDATED","EXPIRED","ERROR","BLOCKED","DATA_INSUFFICIENT","NOT_YET_OBSERVED"}

def _utc(v):
    if not isinstance(v,str) or not v.strip(): raise ValueError("timezone-aware timestamp required")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return d.astimezone(timezone.utc)

def _hash(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def _number(v):
    if isinstance(v,bool) or v is None:return None
    try:n=float(v)
    except (TypeError,ValueError):return None
    return n if math.isfinite(n) else None

def _class(score, blockers, conflicts, coverage):
    if blockers:return "BLOCKED"
    if coverage < 0.4:return "INCOMPLETE"
    if conflicts >= 3:return "CONFLICTED"
    for threshold,label in CLASSES:
        if score>=threshold:return label
    return "NO_OPPORTUNITY" if score<35 else "WEAK"

def assess_opportunities(*, instrument, scenarios, as_of, evidence=None, forecasts=None,
                         thesis=None, lifecycle_by_scenario=None, risk_context=None):
    """Assess and compare candidate opportunities at a strict information cutoff.

    Candidate scenario records are copied into frozen opportunity envelopes.
    Optional sources are cutoff checked; future/invalid source bundles are rejected.
    """
    cutoff=_utc(as_of); lifecycle_by_scenario=lifecycle_by_scenario or {}
    if not isinstance(instrument,str) or not instrument.strip():raise ValueError("instrument required")
    if not isinstance(scenarios,dict) or scenarios.get("schema_version")!="conditional-scenarios/0.1.0":raise ValueError("conditional scenario bundle required")
    if _utc(scenarios.get("as_of"))>cutoff:raise ValueError("scenario bundle exceeds cutoff")
    for name,obj,schema in (("evidence",evidence,"market-evidence/0.1.0"),("forecasts",forecasts,None),("thesis",thesis,None)):
        if obj is None:continue
        if not isinstance(obj,dict):raise ValueError(name+" must be an object")
        if obj.get("as_of") and _utc(obj["as_of"])>cutoff:raise ValueError(name+" exceeds cutoff")
        if schema and obj.get("schema_version")!=schema:raise ValueError(name+" schema mismatch")
    if risk_context is not None and isinstance(risk_context,dict) and risk_context.get("as_of") and _utc(risk_context["as_of"])>cutoff:
        raise ValueError("risk context exceeds cutoff")

    bias=evidence.get("directional_bias","UNKNOWN") if evidence else "UNKNOWN"
    directional_score=_number(evidence.get("directional_evidence_score")) if evidence else None
    tf_rows=evidence.get("timeframes",[]) if evidence else []
    available_tf=[x for x in tf_rows if isinstance(x,dict) and x.get("status")=="AVAILABLE"]
    aligned=sum(1 for x in available_tf if bias in {"BULLISH","BEARISH"} and _number(x.get("score")) is not None and _number(x.get("score"))* (1 if bias=="BULLISH" else -1)>0)
    coverage_ratio=min(1.0,len(available_tf)/4.0)
    forecasts_list=forecasts.get("forecasts",[]) if forecasts else []
    forecast_direction_support=0; forecast_seen=0
    for f in forecasts_list:
        if not isinstance(f,dict):continue
        fd=f.get("directional_bias") or f.get("quantitative_factor_consensus")
        if fd in {"BULLISH","BEARISH"}:
            forecast_seen+=1
            if fd==bias and bias in {"BULLISH","BEARISH"}:forecast_direction_support+=1
    forecast_alignment=(forecast_direction_support/forecast_seen) if forecast_seen else None

    output=[]
    for candidate in scenarios.get("candidates",[]):
        if not isinstance(candidate,dict):continue
        sid=str(candidate.get("scenario_id") or "")
        direction=candidate.get("direction") or candidate.get("hypothesis") or "UNKNOWN"
        state=(lifecycle_by_scenario.get(sid) or {}).get("status")
        blockers=[]; conflicts=[]; components={}
        if not sid:blockers.append("SCENARIO_ID_MISSING")
        if candidate.get("status") not in {"CONDITIONAL_ONLY","ACTIVE","WATCH","WAITING"}:blockers.append("SCENARIO_STATUS_NOT_REVIEWABLE")
        if state in BLOCKED_STATES:blockers.append("LIFECYCLE_BLOCKED:"+str(state))
        if direction not in {"BULLISH","BEARISH"}:blockers.append("DIRECTION_NOT_ACTIONABLE")
        if not candidate.get("trigger"):blockers.append("TRIGGER_MISSING")
        if not candidate.get("invalidation"):blockers.append("INVALIDATION_MISSING")
        structural=20 if candidate.get("trigger") and candidate.get("scenario_type") else 0
        invalidation=15 if candidate.get("invalidation") else 0
        ev=candidate.get("evidence") or []
        evidence_quality=15 if ev and all(isinstance(x,dict) for x in ev) else 0
        components["scenario_definition"]=structural
        components["invalidation_defined"]=invalidation
        components["candidate_evidence_presence"]=evidence_quality

        alignment=0
        for item in ev:
            q=item.get("quantitative_confluence") if isinstance(item,dict) else None
            if isinstance(q,dict):
                if q.get("scenario_alignment")=="SUPPORTIVE":alignment=10
                elif q.get("scenario_alignment")=="CONFLICTING":alignment=-8;conflicts.append("QUANTITATIVE_CONFLICT")
        components["quantitative_confluence"]=alignment

        if bias in {"BULLISH","BEARISH"}:
            directional=10 if direction==bias else -10
        else:directional=0
        components["aggregate_direction_alignment"]=directional
        if direction!=bias and bias in {"BULLISH","BEARISH"}:conflicts.append("AGGREGATE_DIRECTION_CONFLICT")

        mtf=6*(aligned/max(1,len(available_tf))) if available_tf and direction==bias else 0
        components["multi_timeframe_alignment"]=round(mtf,4)
        if available_tf and aligned/len(available_tf)<0.4:conflicts.append("MULTI_TIMEFRAME_DISAGREEMENT")

        fcomp=8*forecast_alignment if forecast_alignment is not None and direction==bias else 0
        components["forecast_alignment"]=round(fcomp,4)
        if forecast_alignment is not None and forecast_alignment<0.5:conflicts.append("FORECAST_DISAGREEMENT")

        thesis_alignment=0
        if thesis and thesis.get("market_directional_bias") in {"BULLISH","BEARISH"}:
            thesis_alignment=6 if thesis["market_directional_bias"]==direction else -6
            if thesis_alignment<0:conflicts.append("THESIS_DIRECTION_CONFLICT")
        components["market_thesis_alignment"]=thesis_alignment

        risk_status=(risk_context or {}).get("status") if isinstance(risk_context,dict) else None
        if risk_status in {"BLOCK","BLOCKED","REJECT","REJECTED"}:blockers.append("RISK_CONTEXT_BLOCKED")
        elif risk_context is None:components["risk_feasibility"]=0
        else:components["risk_feasibility"]=5 if risk_status in {"PASS","CLEAR","REVIEWABLE"} else 0

        conflict_penalty=min(20,5*len(set(conflicts)))
        components["conflict_penalty"]=-conflict_penalty
        freshness=0
        components["freshness_penalty"]=freshness
        raw=sum(v for v in components.values() if isinstance(v,(int,float)))
        score=max(0,min(100,raw))
        source_coverage=sum(1 for v in (evidence,forecasts,thesis) if v is not None)/3
        klass=_class(score,blockers,len(set(conflicts)),source_coverage)
        if klass=="NO_OPPORTUNITY":klass="WEAK"
        record={"opportunity_id":"OP-"+_hash({"instrument":instrument.upper(),"scenario_id":sid,"cutoff":cutoff.isoformat(),"source":scenarios.get("bundle_hash")})[:24],
            "instrument":instrument.upper(),"scenario_id":sid,"direction":direction,"timeframe":candidate.get("timeframe"),
            "scenario_type":candidate.get("scenario_type"),"as_of":cutoff.isoformat(),"reference_price":candidate.get("reference_price"),
            "trigger":candidate.get("trigger"),"invalidation":candidate.get("invalidation"),"lifecycle_state":state or candidate.get("status"),
            "score":round(score,4),"score_interpretation":"DESCRIPTIVE_QUALITY_SCORE_NOT_PROBABILITY",
            "components":components,"classification":klass,"conflicts":sorted(set(conflicts)),"blockers":sorted(set(blockers)),
            "coverage_ratio":round(source_coverage,4),"evidence_refs":candidate.get("evidence_refs",[]),
            "forecast_refs":[f.get("forecast_id") for f in forecasts_list if isinstance(f,dict) and f.get("forecast_id")],
            "scenario_snapshot_hash":_hash(candidate),"probability":None,"expected_return":None,
            "risk_review_required":not blockers and klass not in {"BLOCKED","INCOMPLETE","CONFLICTED","NO_OPPORTUNITY"},
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
        record["opportunity_hash"]=_hash(record);output.append(record)
    output.sort(key=lambda x:(-x["score"],x["opportunity_id"]))
    selectable=[x for x in output if x["risk_review_required"] and x["classification"] not in {"BLOCKED","INCOMPLETE","CONFLICTED"}]
    result={"schema_version":SCHEMA,"instrument":instrument.upper(),"as_of":cutoff.isoformat(),"count":len(output),
        "opportunities":output,"selected_opportunity_id":selectable[0]["opportunity_id"] if selectable else None,
        "selection_status":"SELECTED_FOR_RISK_REVIEW" if selectable else "NO_SELECTABLE_OPPORTUNITY",
        "selection_limitations":["Selection is descriptive and is not an execution or trading decision.",
          "Score components are heuristic, uncalibrated and not probabilities or expected returns.",
          "Missing source coverage does not imply absence of market risk or predictive edge."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["assessment_hash"]=_hash(result);return result
