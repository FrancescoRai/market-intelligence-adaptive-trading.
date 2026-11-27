"""Conservative diagnostics derived from persisted forecast outcome reviews.

Flags sample/coverage limitations; deliberately does not score, rank or tune strategies.
"""
from __future__ import annotations
import hashlib, json
from .forecast_outcome_review import review_persisted_forecast_outcomes

SCHEMA = "forecast-feedback-diagnostics/0.1.0"

def build_forecast_feedback_diagnostics(*, symbol=None, ledger_root=None, min_records=20):
    if not isinstance(min_records,int) or isinstance(min_records,bool) or min_records<1:
        raise ValueError("min_records must be a positive integer")
    review=review_persisted_forecast_outcomes(symbol=symbol,ledger_root=ledger_root)
    overall=review.get("overall",{})
    alerts=[]
    n=overall.get("rate_denominator",0)
    if n<min_records:
        alerts.append({"code":"LOW_CLASSIFIED_SAMPLE","severity":"INFORMATIONAL","observed":n,"required":min_records})
    unclassified=overall.get("unclassified",0)
    if unclassified:
        alerts.append({"code":"UNCLASSIFIED_OUTCOMES","severity":"DATA_QUALITY","count":unclassified})
    unresolved=review.get("forecast_count_without_outcome",0)
    if unresolved:
        alerts.append({"code":"FORECASTS_WITHOUT_PERSISTED_OUTCOME","severity":"COVERAGE","count":unresolved})
    duplicate_ratio=None
    outcomes=review.get("outcome_record_count",0)
    unique=review.get("unique_forecasts_with_outcomes",0)
    if outcomes and unique:
        duplicate_ratio=round((outcomes-unique)/outcomes,6)
        if outcomes>unique:
            alerts.append({"code":"MULTIPLE_OUTCOMES_PER_FORECAST","severity":"INFORMATIONAL","outcome_records":outcomes,"unique_forecasts":unique})
    body={"schema_version":SCHEMA,"symbol_filter":symbol,"min_classified_sample":min_records,
      "source_review_hash":review.get("report_hash"),"overall":overall,"group_count":len(review.get("groups",[])),
      "outcome_records":outcomes,"unique_forecasts_with_outcomes":unique,"unresolved_forecasts":unresolved,
      "multiple_outcome_record_fraction":duplicate_ratio,"alerts":alerts,
      "status":"DIAGNOSTIC_ONLY","limitations":["Diagnostics describe ledger coverage and data sufficiency only.","No strategy ranking, optimization, probability calibration, profitability inference or causal attribution.","Small sample alert is a configurable coverage flag, not a statistical significance test."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    body["diagnostics_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body
