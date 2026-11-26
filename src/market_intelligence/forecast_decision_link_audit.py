"""Exact-reference audit for forecast-to-Decision Memory linkage integrity."""
from __future__ import annotations
from collections import Counter
from .forecast_ledger import list_forecasts
from .decision_memory import list_decisions


def audit_forecast_decision_links(forecast_root, decision_root=None, *, instrument=None):
    """Audit link coverage and dangling/duplicate references without mutating stores."""
    forecasts=list_forecasts(forecast_root)
    selected=[f for f in forecasts if instrument is None or f["instrument"].upper()==instrument.upper()]
    store=decision_root if decision_root is not None else forecast_root
    decisions=list_decisions(store,instrument=instrument,forecast_root=forecast_root)
    ids={f["forecast_id"]:f for f in selected}
    refs=Counter(); source_decisions={}
    dangling=[]; cross_instrument=[]; type_mismatch=[]
    for d in decisions:
        for ref in d.get("forecast_refs",[]):
            fid=ref["forecast_id"]; refs[fid]+=1
            source_decisions.setdefault(fid,[]).append(d["decision_id"])
            if fid not in ids:
                dangling.append({"forecast_id":fid,"decision_id":d["decision_id"],"reason":"NOT_IN_SELECTED_FORECAST_SET"})
                continue
            forecast=ids[fid]
            if forecast["instrument"].upper()!=d["instrument"].upper():
                cross_instrument.append({"forecast_id":fid,"decision_id":d["decision_id"],
                    "forecast_instrument":forecast["instrument"],"decision_instrument":d["instrument"]})
            if forecast["record_type"]=="NO_TRADE" and d["decision_type"]!="NO_TRADE":
                type_mismatch.append({"forecast_id":fid,"decision_id":d["decision_id"],
                    "forecast_type":"NO_TRADE","decision_type":d["decision_type"]})
    duplicates=[{"forecast_id":fid,"reference_count":count,"decision_ids":sorted(source_decisions.get(fid,[]))}
                for fid,count in sorted(refs.items()) if count>1]
    unreferenced=[fid for fid in sorted(ids) if refs[fid]==0]
    return {"schema_version":"forecast-decision-link-audit/0.1.0",
      "filters":{"instrument":instrument},"forecast_count":len(selected),"decision_count":len(decisions),
      "referenced_forecast_count":sum(1 for fid in ids if refs[fid]),\n      "link_coverage": (sum(1 for fid in ids if refs[fid]) / len(ids) if ids else None),\n      "unreferenced_count":len(unreferenced),
      "unreferenced_forecast_ids":unreferenced,"dangling_references":dangling,
      "duplicate_references":duplicates,"cross_instrument_links":cross_instrument,
      "type_mismatches":type_mismatch,
      "status":"CLEAN" if not (dangling or duplicates or cross_instrument or type_mismatch) else "ISSUES_FOUND",
      "limitations":["Audit is exact-ID and read-only; no fuzzy matching or automatic repair.",\n      "Coverage is measured only against the selected forecast set and decisions visible to this query.",
      "Duplicate references are reported, not presumed erroneous, as multiple decisions may reference one forecast.",
      "No execution or authorization semantics are inferred."]}
