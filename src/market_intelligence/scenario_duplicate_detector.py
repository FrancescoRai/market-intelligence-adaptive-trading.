"""Deterministic, fail-safe duplicate scenario detection by stable content fingerprint."""
from __future__ import annotations
import hashlib,json

SCHEMA="scenario-duplicate-detection/0.2.0"


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def detect_duplicates(candidates):
    rows=candidates if isinstance(candidates,list) else []
    groups={};excluded=[]
    for index,candidate in enumerate(rows):
        if not isinstance(candidate,dict):
            excluded.append({"index":index,"reason":"NOT_OBJECT"})
            continue
        identity={
            "instrument":candidate.get("instrument"),
            "timeframe":candidate.get("timeframe"),
            "direction":candidate.get("direction"),
            "type":candidate.get("scenario_type"),
            "trigger":candidate.get("trigger"),
            "invalidation":candidate.get("invalidation"),
        }
        try:
            fingerprint=_hash(identity)
        except (TypeError,ValueError,OverflowError) as exc:
            raw_id=candidate.get("scenario_id")
            safe_id=raw_id if isinstance(raw_id,str) and raw_id else None
            excluded.append({"index":index,"scenario_id":safe_id,
                             "reason":"NON_CANONICAL_FINGERPRINT_INPUT","error_type":type(exc).__name__})
            continue
        groups.setdefault(fingerprint,[]).append(candidate.get("scenario_id"))
    duplicates=[
        {"fingerprint":key,"scenario_ids":ids,"duplicate_count":len(ids)-1}
        for key,ids in sorted(groups.items()) if len(ids)>1
    ]
    payload={
        "schema_version":SCHEMA,"candidate_count":len(rows),
        "eligible_count":sum(len(ids) for ids in groups.values()),
        "excluded_count":len(excluded),"excluded":excluded,
        "duplicate_groups":duplicates,
        "duplicate_count":sum(group["duplicate_count"] for group in duplicates),
        "action":"REPORT_ONLY",
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    payload["report_hash"]=_hash(payload)
    return payload
