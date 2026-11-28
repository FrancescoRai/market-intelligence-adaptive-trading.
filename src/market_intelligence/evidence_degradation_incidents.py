"""Create explicit source degradation incidents without changing source weights."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math


def _utc(value):
    if not isinstance(value,str) or not value.strip():raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def record_evidence_degradation(items,*,as_of):
    cutoff=_utc(as_of);incidents=[];skipped=[]
    for index,row in enumerate(items or []):
        if not isinstance(row,dict):continue
        try:
            available=_utc(row.get("available_at")) if row.get("available_at") is not None else None
            if available is not None and available>cutoff:
                skipped.append({"index":index,"reason":"SOURCE_AFTER_CUTOFF"});continue
        except (TypeError,ValueError):
            skipped.append({"index":index,"reason":"INVALID_SOURCE_TIMESTAMP"});continue
        codes=[]
        if row.get("freshness") in ("STALE","EXPIRED","BLOCKED"):codes.append("STALE_EVIDENCE")
        if row.get("quality") in ("INVALID","DEGRADED","LOW","BLOCKED"):codes.append("QUALITY_DEGRADED")
        if row.get("available") is False:codes.append("SOURCE_UNAVAILABLE")
        coverage=row.get("coverage")
        if coverage is not None:
            try: numeric=float(coverage)
            except (TypeError,ValueError,OverflowError):numeric=None
            if numeric is None or not math.isfinite(numeric) or numeric<1:codes.append("INCOMPLETE_OR_INVALID_COVERAGE")
        if codes:
            incidents.append({"source_id":row.get("source_id"),"family":row.get("source_family"),
                "instrument":row.get("instrument"),"timeframe":row.get("timeframe"),
                "available_at":available.isoformat() if available else None,
                "reason_codes":sorted(set(codes)),"as_of":cutoff.isoformat(),"reported_only":True})
    payload={"schema_version":"evidence-degradation-incidents/0.2.0","as_of":cutoff.isoformat(),
        "incidents":incidents,"count":len(incidents),"skipped":skipped,"automatic_source_weighting":False,
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
