"""Evidence-based hypothesis comparison (deterministic, non-probabilistic).

Evaluates a supplied set of explicit hypotheses against an evidence graph while
preserving support, contradiction, missing evidence and causal provenance.
It deliberately does not rank hypotheses by a score or produce probabilities.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCHEMA = "hypothesis-comparison/0.1.0"
_ALLOWED = {"eq", "ne", "gt", "gte", "lt", "lte", "in", "contains"}

def _utc(value):
    if not isinstance(value, str): raise ValueError("timestamp string required")
    d = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if d.tzinfo is None: raise ValueError("timestamp must be timezone-aware")
    return d.astimezone(timezone.utc)

def _get(payload, path):
    cur=payload
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur: return None
        cur=cur[part]
    return cur

def _match(actual, rule):
    op=rule.get("operator"); expected=rule.get("value")
    if op not in _ALLOWED: raise ValueError(f"unsupported predicate operator {op}")
    try:
        if op=="eq": return actual==expected
        if op=="ne": return actual!=expected
        if op=="gt": return actual is not None and actual>expected
        if op=="gte": return actual is not None and actual>=expected
        if op=="lt": return actual is not None and actual<expected
        if op=="lte": return actual is not None and actual<=expected
        if op=="in": return actual in expected
        if op=="contains": return expected in actual
    except (TypeError, ValueError): return False
    return False

def compare_hypotheses(graph, hypotheses, *, as_of=None):
    if not isinstance(graph,dict) or not isinstance(graph.get("nodes"),list):
        raise ValueError("graph with nodes required")
    cutoff=_utc(as_of or graph.get("as_of"))
    if _utc(graph.get("as_of"))>cutoff: raise ValueError("graph cutoff exceeds requested cutoff")
    nodes=[]
    ids=set()
    for node in graph["nodes"]:
        if not isinstance(node,dict): raise ValueError("node must be object")
        nid=node.get("node_id")
        if not isinstance(nid,str) or not nid: raise ValueError("node_id required")
        if nid in ids: raise ValueError("duplicate evidence node id")
        ids.add(nid)
        avail=_utc(node.get("available_at"))
        if avail>cutoff: raise ValueError("post-cutoff node in graph")
        nodes.append(node)
    if not isinstance(hypotheses,list) or not hypotheses: raise ValueError("hypotheses list required")
    outputs=[]
    hypothesis_ids=set()
    for h in hypotheses:
        if not isinstance(h,dict) or not isinstance(h.get("hypothesis_id"),str) or not h["hypothesis_id"].strip():
            raise ValueError("each hypothesis requires hypothesis_id")
        hid=h["hypothesis_id"].strip()
        if hid in hypothesis_ids: raise ValueError("duplicate hypothesis_id")
        hypothesis_ids.add(hid)
        predicates=h.get("predicates")
        if not isinstance(predicates,list) or not predicates: raise ValueError("each hypothesis requires predicates")
        support=[]; contradict=[]; unknown=[]
        for p in predicates:
            if not isinstance(p,dict) or p.get("role") not in {"SUPPORTS","CONTRADICTS"}:
                raise ValueError("predicate role must be SUPPORTS or CONTRADICTS")
            collection=p.get("source_collection"); field=p.get("field"); tf=p.get("timeframe")
            if not isinstance(collection,str) or not collection.strip() or not isinstance(field,str) or not field.strip():
                raise ValueError("predicate requires source_collection and field")
            if p.get("operator") not in _ALLOWED: raise ValueError("invalid predicate operator")
            minimum=p.get("min_matches",1)
            if not isinstance(minimum,int) or isinstance(minimum,bool) or minimum<1: raise ValueError("min_matches must be a positive integer")
            matching=[n for n in nodes if n.get("source_collection")==collection and (tf is None or n.get("timeframe")==tf)]
            observed=[n for n in matching if _get(n.get("payload",{}),field) is not None]
            satisfied=[n for n in observed if _match(_get(n.get("payload",{}),field),p)]
            refs=[{"node_id":n["node_id"],"available_at":n["available_at"],"source_collection":collection,"timeframe":n.get("timeframe")} for n in satisfied]
            item={"source_collection":collection,"field":field,"operator":p["operator"],"value":p.get("value"),"timeframe":tf,"matched_count":len(satisfied),"observed_count":len(observed),"eligible_count":len(matching),"evidence_refs":refs}
            if not matching or not observed:
                unknown.append(item)
            elif len(satisfied)>=minimum:
                (support if p["role"]=="SUPPORTS" else contradict).append(item)
            else:
                # A predicate not met is not automatically evidence of the opposite thesis.
                unknown.append(item)
        status="UNRESOLVED"
        if support and not contradict and not unknown: status="SUPPORTED_WITHIN_CONFIGURED_EVIDENCE"
        elif contradict and not support and not unknown: status="CONTRADICTED_WITHIN_CONFIGURED_EVIDENCE"
        elif support and contradict: status="CONFLICTING_EVIDENCE"
        elif support: status="PARTIAL_SUPPORT"
        elif contradict: status="PARTIAL_CONTRADICTION"
        result={"hypothesis_id":h["hypothesis_id"],"statement":h.get("statement"),"status":status,"supporting":support,"contradicting":contradict,"unknown_or_unobserved":unknown,"limitations": ["Predicate matches are evidence bookkeeping, not likelihood ratios or calibrated probabilities.","Absence of a matching predicate is not automatically evidence for the opposing hypothesis."]}
        outputs.append(result)
    body={"schema_version":SCHEMA,"instrument":graph.get("instrument"),"as_of":cutoff.isoformat(),"graph_hash":graph.get("bundle_hash"),"hypotheses":outputs,"decision": "NO_SINGLE_HYPOTHESIS_SELECTED"}
    body["comparison_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body
