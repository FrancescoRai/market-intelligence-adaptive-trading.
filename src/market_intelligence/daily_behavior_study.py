"""Point-in-time descriptive study of daily continuation and reversal behavior."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA = "daily-behavior-study/0.1.0"

def _utc(value):
    if not isinstance(value, str): raise ValueError("timezone-aware timestamp required")
    stamp=datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None or stamp.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return stamp.astimezone(timezone.utc)

def study_daily_behavior(rows, *, as_of, minimum_sample=20):
    cutoff=_utc(as_of)
    if not isinstance(rows, list): raise ValueError("daily bars must be a list")
    if isinstance(minimum_sample,bool) or not isinstance(minimum_sample,int) or minimum_sample < 1:
        raise ValueError("minimum_sample must be a positive integer")
    parsed=[]; skipped=[]
    for row in rows:
        if not isinstance(row,dict):
            skipped.append("INVALID_ROW"); continue
        try:
            opened=_utc(row.get("time")); o=float(row["open"]); c=float(row["close"])
            if not math.isfinite(o) or not math.isfinite(c) or o <= 0 or c <= 0: raise ValueError
        except (ValueError,TypeError,KeyError,OverflowError):
            skipped.append("INVALID_BAR"); continue
        parsed.append((opened,o,c))
    parsed.sort(key=lambda x:x[0])
    if len({x[0] for x in parsed}) != len(parsed):
        raise ValueError("duplicate daily bar timestamps")
    # A daily bar close is known only at the next daily bar open. Exclude both
    # the current incomplete bar and any close that became known after cutoff.
    closed=[]
    for i,(opened,o,c) in enumerate(parsed[:-1]):
        available=parsed[i+1][0]
        if available <= cutoff:
            direction="BULLISH" if c>o else "BEARISH" if c<o else "FLAT"
            closed.append({"date":opened.date().isoformat(),"direction":direction,"available_at":available.isoformat()})
    transitions={key:{"count":0,"continued":0,"reversed":0,"flat_next":0} for key in ("BULLISH","BEARISH")}
    examples=[]
    for prev,nxt in zip(closed,closed[1:]):
        if prev["direction"] not in transitions: continue
        bucket=transitions[prev["direction"]]; bucket["count"]+=1
        if nxt["direction"]==prev["direction"]: bucket["continued"]+=1
        elif nxt["direction"] in transitions: bucket["reversed"]+=1
        else: bucket["flat_next"]+=1
        examples.append({"previous_date":prev["date"],"previous_direction":prev["direction"],
            "next_date":nxt["date"],"next_direction":nxt["direction"],"observed_by":nxt["available_at"]})
    for direction,bucket in transitions.items():
        denominator=bucket["continued"]+bucket["reversed"]
        bucket["continuation_rate"]=bucket["continued"]/denominator if denominator else None
        bucket["reversal_rate"]=bucket["reversed"]/denominator if denominator else None
        bucket["review_status"]="INSUFFICIENT_SAMPLE" if denominator<minimum_sample else "DESCRIPTIVE_PATTERN_FOR_HUMAN_REVIEW"
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat().replace("+00:00","Z"),
        "closed_daily_bars":len(closed),"transitions":transitions,"examples":examples[-20:],
        "skipped_count":len(skipped),"limitations":["Daily open/close transitions are descriptive, not predictive or causal.",
            "No fills, costs, session calendar adjustments, news attribution or strategy P&L are modeled.",
            "Only a later daily-bar open confirms a prior daily-bar close; incomplete bars are excluded.",
            "Sample thresholds request human review only and never create or change trading rules."],
        "learning_enabled":False,"parameter_updates_permitted":False,"execution_authorized":False,
        "order_submission_allowed":False,"live_trading_enabled":False}
    payload["study_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
