"""Descriptive decision-memory analytics with cutoff filtering."""
from __future__ import annotations
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib,json
from .decision_memory import list_decisions
def _utc(v):
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return d.astimezone(timezone.utc)
def build_decision_analytics(root,*,as_of=None,instrument=None,forecast_root=None):
 cutoff=_utc(as_of) if as_of else None
 records=[d for d in list_decisions(root,instrument=instrument,forecast_root=forecast_root) if cutoff is None or _utc(d["decision_at"])<=cutoff]
 counts=Counter(d["decision_type"] for d in records); risk=Counter(d["risk_assessment"]["status"] for d in records)
 by_instrument=defaultdict(Counter);by_day=defaultdict(Counter)
 for d in records:
  by_instrument[d["instrument"]][d["decision_type"]]+=1
  by_day[d["decision_at"][:10]][d["decision_type"]]+=1
 total=len(records)
 body={"schema_version":"decision-analytics/0.1.0","as_of":cutoff.isoformat().replace("+00:00","Z") if cutoff else None,"filters":{"instrument":instrument},"summary":{"total_decisions":total,"counts_by_type":dict(sorted(counts.items())),"counts_by_risk_status":dict(sorted(risk.items())),"trade_candidate_share":counts["TRADE_CANDIDATE"]/total if total else None,"no_trade_share":counts["NO_TRADE"]/total if total else None,"defer_share":counts["DEFER"]/total if total else None},"by_instrument":[{"instrument":k,"counts":dict(sorted(v.items())),"total":sum(v.values())} for k,v in sorted(by_instrument.items())],"by_day":[{"date":k,"counts":dict(sorted(v.items())),"total":sum(v.values())} for k,v in sorted(by_day.items())],"decision_ids":[d["decision_id"] for d in records],"limitations":["Descriptive memory analytics; not a profitability, predictive skill, or strategy-quality estimate.","Recorded decision categories may reflect incomplete or missing upstream evidence.","External execution is not inferred from decision records."]}
 body["analytics_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 return body
