"""Evidence graph scenario evaluation with causal cutoffs and multi-timeframe support."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCENARIO_SCHEMA_VERSION = "scenario-evaluator/0.1.0"
OPS = {"eq", "ne", "gt", "gte", "lt", "lte", "in", "contains"}

def _dt(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} requires ISO timestamp")
    try: parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc: raise ValueError(f"{field} invalid timestamp") from exc
    if parsed.tzinfo is None: raise ValueError(f"{field} requires timezone")
    return parsed.astimezone(timezone.utc)

def _timeframe(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("require an explicit timeframe")
    return value.strip().upper()

def _field(payload, path):
    parts=path.split(".")
    if parts and parts[0]=="payload": parts=parts[1:]
    cur=payload
    for part in parts:
        if not isinstance(cur,dict) or part not in cur: return None
        cur=cur[part]
    return cur

def _match(actual,op,expected):
    if op not in OPS: raise ValueError(f"unsupported operator: {op}")
    try:
        if op=="eq": return actual==expected
        if op=="ne": return actual!=expected
        if op=="gt": return actual is not None and actual>expected
        if op=="gte": return actual is not None and actual>=expected
        if op=="lt": return actual is not None and actual<expected
        if op=="lte": return actual is not None and actual<=expected
        if op=="in": return actual in expected
        if op=="contains": return expected in actual
    except (TypeError,ValueError): return False
    return False

def _required(req):
    if isinstance(req,str): return {"source_collection":req}
    if not isinstance(req,dict) or not isinstance(req.get("source_collection"),str):
        raise ValueError("required source must be string or source_collection object")
    return dict(req)

def evaluate_scenarios(evidence_graph, definitions):
    if not isinstance(evidence_graph,dict) or not isinstance(evidence_graph.get("nodes"),list):
        raise ValueError("evidence graph must contain nodes")
    if not isinstance(definitions,list): raise ValueError("scenario definitions must be a list")
    instrument=str(evidence_graph.get("instrument","")).upper()
    cutoff=_dt(evidence_graph.get("as_of"),"evidence graph as_of")
    raw_graph_tfs=evidence_graph.get("timeframes",[])
    if not isinstance(raw_graph_tfs,list): raise ValueError("evidence graph timeframes must be a list")
    graph_tfs=[_timeframe(x) for x in raw_graph_tfs]
    if len(set(graph_tfs))!=len(graph_tfs): raise ValueError("duplicate evidence graph timeframes")
    nodes=[]
    ids=set()
    for n in evidence_graph["nodes"]:
        if not isinstance(n,dict): raise ValueError("evidence nodes must be objects")
        nid=n.get("node_id")
        if not isinstance(nid,str) or not nid.strip(): raise ValueError("node_id required")
        if nid in ids: raise ValueError("duplicate evidence node_id")
        ids.add(nid)
        avail=_dt(n.get("available_at"),"node available_at")
        if avail>cutoff: raise ValueError("future evidence unavailable at graph cutoff")
        if n.get("instrument") and str(n["instrument"]).upper()!=instrument: continue
        normalized=dict(n); normalized["_available"]=avail
        if n.get("timeframe") is not None:
            normalized["_tf"]=_timeframe(n["timeframe"])
        elif evidence_graph.get("timeframe") and str(evidence_graph.get("timeframe")).upper()!="MULTI":
            normalized["_tf"]=_timeframe(evidence_graph["timeframe"])
        nodes.append(normalized)
    results=[]
    definition_ids=set()
    for definition in definitions:
        if not isinstance(definition,dict): raise ValueError("scenario definition must be object")
        d=dict(definition)
        sid=d.get("scenario_id")
        if not isinstance(sid,str) or not sid.strip(): raise ValueError("scenario_id required")
        if sid in definition_ids: raise ValueError("duplicate scenario_id in evaluation definitions")
        definition_ids.add(sid)
        if d.get("instrument") and str(d["instrument"]).upper()!=instrument: raise ValueError("scenario instrument mismatch")
        direction=d.get("hypothesis")
        if not isinstance(direction,str) or direction.upper() not in {"BULLISH","BEARISH","NEUTRAL","CONDITIONAL"}: raise ValueError("invalid hypothesis")
        tf_raw=d.get("timeframes",[])
        tfs=[_timeframe(t) for t in tf_raw]
        if tfs and len(set(tfs))!=len(tfs): raise ValueError("duplicate scenario timeframe")
        is_mtf=(d.get("timeframe","").upper()=="MULTI" or bool(tfs))
        if is_mtf and not tfs: raise ValueError("multi-timeframe scenario requires timeframes")
        if not is_mtf: tfs=[_timeframe(d.get("timeframe") or evidence_graph.get("timeframe"))]
        reqs=[_required(x) for x in d.get("required_sources",[])]
        triggers=d.get("triggers",[])
        invalidations=d.get("invalidations",[])
        if not isinstance(triggers,list) or not isinstance(invalidations,list): raise ValueError("trigger/invalidation rules must be lists")
        for rule in triggers+invalidations:
            if not isinstance(rule,dict): raise ValueError("conditions must be objects")
            if rule.get("operator") not in OPS: raise ValueError(f"unsupported operator: {rule.get('operator')}")
            if is_mtf and not rule.get("timeframe"): raise ValueError("multi-timeframe conditions require an explicit timeframe")
        # MTF source coverage schema is keyed by timeframe. Single TF schema by source collection.
        missing_tfs=[tf for tf in tfs if is_mtf and tf not in graph_tfs]
        missing_sources=[]
        for req in reqs:
            collection=req["source_collection"]; reqtf=req.get("timeframe")
            if is_mtf and not reqtf: raise ValueError("multi-timeframe required sources require explicit timeframe")
            if not is_mtf and reqtf and _timeframe(reqtf)!=tfs[0]:
                raise ValueError("single-timeframe required source timeframe mismatch")
            if is_mtf:
                cov=evidence_graph.get("source_coverage_by_timeframe",{}).get(_timeframe(reqtf),{})
                rows=cov.get(collection,{}).get("eligible_rows",0) if isinstance(cov,dict) else 0
                if rows<=0: missing_sources.append({"source_collection":collection,"timeframe":_timeframe(reqtf)})
            else:
                cov=evidence_graph.get("source_coverage",{}).get(collection,{})
                rows=cov.get("eligible_rows",0) if isinstance(cov,dict) else 0
                if rows<=0: missing_sources.append(collection)
        if is_mtf:
            coverage_keys=set(evidence_graph.get("source_coverage_by_timeframe",{}))
            if graph_tfs and coverage_keys and coverage_keys!=set(graph_tfs): raise ValueError("coverage keys do not match graph timeframes")
        def evaluate_rules(rules,kind):
            output=[]
            for rule in rules:
                collection=rule.get("source_collection")
                field=rule.get("field")
                if not isinstance(collection,str) or not collection: raise ValueError(f"{kind} source_collection required")
                if not isinstance(field,str) or not field.strip(): raise ValueError(f"{kind} field required")
                tf=_timeframe(rule["timeframe"]) if rule.get("timeframe") else (None if is_mtf else tfs[0])
                if is_mtf and tf is None: raise ValueError("multi-timeframe conditions require an explicit timeframe")
                if not is_mtf and tf and tf!=tfs[0]:
                    raise ValueError("single-timeframe condition timeframe mismatch")
                eligible=[n for n in nodes if n.get("source_collection")==collection and (tf is None or n.get("_tf")==tf)]
                matches=[]
                for n in eligible:
                    payload=n.get("payload",{})
                    actual=_field(payload,field)
                    # Missing fields never satisfy a condition, including equality to null.
                    parts=field.split(".")
                    cursor=payload
                    if parts and parts[0]=="payload": parts=parts[1:]
                    field_present=True
                    for part in parts:
                        if not isinstance(cursor,dict) or part not in cursor:
                            field_present=False; break
                        cursor=cursor[part]
                    if field_present and _match(actual,rule["operator"],rule.get("value")): matches.append(n["node_id"])
                output.append({"source_collection":collection,"timeframe":tf,"matched":bool(matches),"matched_node_ids":matches,"eligible_node_count":len(eligible)})
            return output
        te=evaluate_rules(triggers,"trigger")
        ie=evaluate_rules(invalidations,"invalidation")
        if missing_tfs or missing_sources: status="INSUFFICIENT_DATA"
        elif any(x["matched"] for x in ie): status="INVALIDATED"
        elif not te: status="WAITING"
        elif all(x["matched"] for x in te): status="ACTIVE"
        elif any(x["matched"] for x in te): status="WATCH"
        else: status="WAITING"
        cov={"missing_sources":missing_sources}
        if is_mtf: cov["missing_timeframes"]=missing_tfs
        result={"scenario_id":sid,"title":d.get("title",sid),"instrument":instrument,"hypothesis":direction.upper(),"timeframe":d.get("timeframe",tfs[0]),"status":status,"trigger_evaluations":te,"invalidation_evaluations":ie,"coverage":cov,"as_of":cutoff.isoformat().replace("+00:00","Z"),"execution_authorized":False}
        if is_mtf: result["timeframes"]=tfs
        results.append(result)
    return results

# Preserve the previously published validation/build API.
from datetime import datetime, timezone
import hashlib, json
SCENARIO_SCHEMA_VERSION_VALIDATION="scenario/0.1.0"
VALID_DIRECTIONS={"BULLISH","BEARISH","NEUTRAL","CONDITIONAL"}
def _utc(value,field):
    return _dt(value,field)
def _canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def validate_scenario(scenario,*,as_of):
    cutoff=_dt(as_of,"as_of")
    if not isinstance(scenario,dict): raise ValueError("scenario must be an object")
    result=dict(scenario); result["schema_version"]=result.get("schema_version",SCENARIO_SCHEMA_VERSION_VALIDATION)
    if result["schema_version"]!=SCENARIO_SCHEMA_VERSION_VALIDATION: raise ValueError("Unsupported scenario schema")
    for f in ("scenario_id","instrument","hypothesis","statement"):
        if not isinstance(result.get(f),str) or not result[f].strip(): raise ValueError(f"{f} must be non-empty")
    result["hypothesis"]=result["hypothesis"].upper()
    if result["hypothesis"] not in VALID_DIRECTIONS: raise ValueError("Unsupported hypothesis direction")
    for f in ("created_at","expires_at"):
        result[f]=_utc(result.get(f),f).isoformat().replace("+00:00","Z")
    created=_utc(result["created_at"],"created_at"); expiry=_utc(result["expires_at"],"expires_at")
    if created>cutoff: raise ValueError("Scenario created after cutoff")
    if expiry<=created: raise ValueError("expires_at must follow created_at")
    for f in ("trigger","invalidation"):
        if not isinstance(result.get(f),(dict,list)) or not result[f]: raise ValueError(f"{f} must be explicit structured conditions")
    refs=result.get("evidence_refs",[])
    if not isinstance(refs,list): raise ValueError("evidence_refs must be a list")
    seen=set(); normalized=[]
    for ref in refs:
        if not isinstance(ref,dict): raise ValueError("evidence_refs must contain objects")
        eid=ref.get("evidence_id")
        if not isinstance(eid,str) or not eid.strip(): raise ValueError("evidence_id missing")
        if eid in seen: raise ValueError(f"duplicate evidence_id: {eid}")
        seen.add(eid); available=_utc(ref.get("available_at"),"evidence.available_at")
        if available>cutoff: raise ValueError("Evidence unavailable at scenario cutoff")
        normalized.append({**ref,"available_at":available.isoformat().replace("+00:00","Z")})
    result["evidence_refs"]=normalized
    result["status"]=result.get("status","ACTIVE")
    if result["status"] not in {"ACTIVE","INVALIDATED","EXPIRED","RESOLVED","SUPERSEDED"}: raise ValueError("Unsupported scenario status")
    result.setdefault("limitations",[])
    if not isinstance(result["limitations"],list): raise ValueError("limitations must be a list")
    result["content_hash"]=hashlib.sha256(_canonical({k:v for k,v in result.items() if k!="content_hash"}).encode()).hexdigest()
    return result
def build_scenario_set(candidates,*,instrument,as_of):
    if not isinstance(candidates,list) or not candidates: raise ValueError("candidates must be a non-empty list")
    cutoff=_dt(as_of,"as_of"); scenarios=[]; ids=set()
    for item in candidates:
        if not isinstance(item,dict): raise ValueError("candidate must be an object")
        candidate=dict(item)
        if candidate.get("instrument",instrument).upper()!=instrument.upper(): raise ValueError("scenario instrument mismatch")
        candidate["instrument"]=instrument.upper(); candidate.setdefault("created_at",as_of)
        if not candidate.get("expires_at"): raise ValueError("candidate expiry is required; horizon must not be invented")
        scenario=validate_scenario(candidate,as_of=as_of)
        if scenario["scenario_id"] in ids: raise ValueError("Duplicate scenario_id in scenario set")
        ids.add(scenario["scenario_id"]); scenarios.append(scenario)
    directions={s["hypothesis"] for s in scenarios}
    return {"schema_version":"scenario-set/0.1.0","instrument":instrument.upper(),"as_of":cutoff.isoformat().replace("+00:00","Z"),"scenario_count":len(scenarios),"alternatives_present":len(directions)>1,"scenarios":scenarios,"execution_authorized":False}
