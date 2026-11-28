"""Detect overlap among timezone-aware economic event risk windows."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json

SCHEMA="event-overlap-detector/0.2.0"


def _time(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timestamp text required")
    # Keep backwards compatibility for homogeneous legacy HH:MM test fixtures.
    if len(value)==5 and value[2]==":":
        hour,minute=int(value[:2]),int(value[3:])
        if not (0<=hour<=23 and 0<=minute<=59):
            raise ValueError("invalid legacy clock time")
        return (0,hour*60+minute)
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return (1,parsed.astimezone(timezone.utc))


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def detect_event_overlaps(events,*,as_of=None):
    cutoff=None
    if as_of is not None:
        cutoff=_time(as_of)
        if cutoff[0]!=1:
            raise ValueError("as_of must be a timezone-aware ISO timestamp")
    rows=[];excluded=[]
    for index,event in enumerate(events or []):
        if not isinstance(event,dict):
            excluded.append({"index":index,"reason":"NOT_OBJECT"});continue
        start=event.get("window_start") or event.get("start")
        end=event.get("window_end") or event.get("end")
        try:
            start_key=_time(start);end_key=_time(end)
            if start_key[0]!=end_key[0]:
                raise ValueError("mixed timestamp formats")
            if not start_key<end_key:
                raise ValueError("end must follow start")
        except (TypeError,ValueError,OverflowError) as exc:
            excluded.append({"index":index,"event_id":event.get("event_id"),"reason":"INVALID_INTERVAL","detail":str(exc)})
            continue
        scheduled=event.get("scheduled_at")
        if scheduled is not None:
            try: scheduled_key=_time(scheduled)
            except (TypeError,ValueError,OverflowError):
                excluded.append({"index":index,"event_id":event.get("event_id"),"reason":"INVALID_SCHEDULED_AT"});continue
            if scheduled_key[0]!=start_key[0] or not (start_key<=scheduled_key<=end_key):
                excluded.append({"index":index,"event_id":event.get("event_id"),"reason":"SCHEDULE_OUTSIDE_WINDOW"});continue
        else:
            scheduled_key=None
        if cutoff is not None and start_key[0]!=1:
            excluded.append({"index":index,"event_id":event.get("event_id"),"reason":"TIME_ONLY_INTERVAL_NOT_CUTOFF_SAFE"});continue
        rows.append({"event_id":event.get("event_id"),"start":start,"end":end,
                     "start_key":start_key,"end_key":end_key,"scheduled_at":scheduled,
                     "impact":event.get("impact"),"scope_type":event.get("scope_type"),
                     "currencies_or_assets":event.get("currencies_or_assets")})

    rows.sort(key=lambda row:(row["start_key"],row["end_key"],str(row["event_id"])))
    overlaps=[]
    for i,left in enumerate(rows):
        for right in rows[i+1:]:
            if left["start_key"][0]==right["start_key"][0] and right["start_key"]>=left["end_key"]:
                break
            if right["start_key"]<left["end_key"] and right["end_key"]>left["start_key"]:
                overlaps.append({
                    "event_a":left["event_id"],"event_b":right["event_id"],
                    "start_a":left["start"],"end_a":left["end"],
                    "start_b":right["start"],"end_b":right["end"],
                    "overlap_start":max(left["start_key"],right["start_key"])[1].isoformat() if left["start_key"][0]==1 else None,
                    "overlap_end":min(left["end_key"],right["end_key"])[1].isoformat() if left["start_key"][0]==1 else None,
                    "impact_a":left["impact"],"impact_b":right["impact"],
                    "currently_active":bool(cutoff is not None and
                        max(left["start_key"],right["start_key"])<=cutoff and
                        min(left["end_key"],right["end_key"])>cutoff),
                })
    payload={"schema_version":SCHEMA,"as_of":as_of,"event_count":len(rows),
        "overlap_count":len(overlaps),"overlaps":overlaps,"excluded":excluded,
        "interpretation":"INTERVAL_OVERLAP_ONLY",
        "limitations":["Overlap is descriptive and does not increase risk severity automatically.",
        "Intervals require timezone-aware timestamps for runtime use; time-only compatibility is for legacy tests only.",
        "No causal event surprise or price-response inference."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["overlap_hash"]=_hash(payload)
    return payload
