"""A417 replay research diagnostics: provenance and subgroup coverage, not validation."""
from __future__ import annotations
from collections import defaultdict
import hashlib, json

def build_replay_research_diagnostics(*, results, dataset_fingerprint, dataset_metadata):
    if not isinstance(results,list) or not isinstance(dataset_fingerprint,str) or len(dataset_fingerprint)!=64:
        raise ValueError("valid results and dataset fingerprint required")
    closed=[r for r in results if isinstance(r,dict) and r.get("status")=="CLOSED"]
    groups=defaultdict(list)
    cost_sources=defaultdict(int)
    for r in closed:
        tags=r.get("research_tags",{})
        if not isinstance(tags,dict): tags={}
        keys=(("instrument",r.get("instrument") or tags.get("instrument") or "UNSPECIFIED"),
              ("timeframe",r.get("timeframe") or tags.get("timeframe") or "UNSPECIFIED"),
              ("methodology",r.get("methodology") or tags.get("methodology") or "UNSPECIFIED"),
              ("regime",r.get("regime") or tags.get("regime") or "UNSPECIFIED"))
        for key,value in keys: groups[(key,value)].append(r)
        cost_sources[str(r.get("cost_source","UNKNOWN"))]+=1
    cohorts=[]
    for (field,value),rows in sorted(groups.items()):
        net=[]
        for r in rows:
            try: n=float(r["net_r"])
            except (TypeError,ValueError,KeyError): continue
            if not (n==n and abs(n)!=float("inf")): continue
            net.append(n)
        cohorts.append({"dimension":field,"value":value,"closed_count":len(rows),
                        "valid_net_r_count":len(net),"sum_net_r":str(sum(net)) if net else None,
                        "mean_net_r":str(sum(net)/len(net)) if net else None})
    metadata=dataset_metadata if isinstance(dataset_metadata,dict) else {}
    missing_provenance=[]
    for field in ("source","source_version","coverage_start","coverage_end","timezone","instrument_mapping"):
        if metadata.get(field) in (None,""): missing_provenance.append(field)
    report={"schema_version":"replay-research-diagnostics/0.1.0",
      "dataset_fingerprint":dataset_fingerprint,"closed_result_count":len(closed),
      "cost_source_counts":dict(sorted(cost_sources.items())),"cohorts":cohorts,
      "dataset_provenance_missing_fields":missing_provenance,
      "limitations":["Cohort aggregates are descriptive and subject to selection/survivorship bias.",
                    "No independent dataset or strategy validation is implied.",
                    "Unspecified tags remain UNSPECIFIED; no labels are inferred."],
      "research_only":True,"validation_claim":"NOT_ESTABLISHED",
      "learning_enabled":False,"trading_authorized":False,"execution_authorized":False}
    report["report_hash"]=hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    return report
