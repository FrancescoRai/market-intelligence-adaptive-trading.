"""Integrity/coverage review for append-only forecast ledger records."""
from __future__ import annotations
from collections import Counter
import hashlib,json
from pathlib import Path
from .forecast_ledger import list_forecasts,load_outcomes
SCHEMA="forecast-ledger-integrity-review/0.1.0"

def audit_forecast_ledger(*,root,instrument=None):
    forecasts=list_forecasts(root);eligible=[f for f in forecasts if instrument is None or str(f.get("instrument","")).upper()==instrument.upper()]
    counts=Counter();outcomes_count=0;duplicate_linked=[];outcome_ids=set();forecast_ids=set()
    for f in eligible:
        fid=f.get("forecast_id");forecast_ids.add(fid)
        outcomes=load_outcomes(root,fid);counts["FORECASTS_WITH_OUTCOMES" if outcomes else "FORECASTS_WITHOUT_OUTCOMES"]+=1
        outcomes_count+=len(outcomes)
        if len(outcomes)>1:duplicate_linked.append({"forecast_id":fid,"outcome_count":len(outcomes)})
        for o in outcomes:
            oid=(fid,o.get("outcome_id"))
            if oid in outcome_ids:counts["DUPLICATE_OUTCOME_ID_ACROSS_LINKS"]+=1
            outcome_ids.add(oid)
    body={"schema_version":SCHEMA,"instrument_filter":instrument,"forecast_count":len(eligible),
      "forecast_id_count":len(forecast_ids),"outcome_record_count":outcomes_count,"unique_outcome_id_count":len(outcome_ids),
      "coverage_counts":dict(sorted(counts.items())),"multiple_outcomes_per_forecast":duplicate_linked,
      "status":"LEDGER_READ_ONLY_AUDIT","limitations":["The underlying ledger readers validate stored schemas and normalized payloads.","This report measures record coverage, not forecast quality or returns.","No records are changed or repaired automatically."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    body["audit_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body
