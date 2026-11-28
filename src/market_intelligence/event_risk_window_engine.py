"""Event-risk window evaluator for timestamped, provenance-bearing calendars.

A genuinely empty calendar is accepted only when accompanied by an explicit,
cutoff-valid provider snapshot. Missing calendar data is never interpreted as
proof that no market events exist.
"""
from __future__ import annotations
from datetime import datetime,timezone,timedelta
import hashlib,json,math


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timestamp text required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone required")
    return parsed.astimezone(timezone.utc)


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def evaluate_event_risk(events,*,as_of,instrument=None,pre_event_minutes=30,post_event_minutes=30,minimum_impact="HIGH"):
    cutoff=_utc(as_of)
    threshold={"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}.get(str(minimum_impact).upper())
    if threshold is None:
        raise ValueError("invalid minimum impact")
    for label,value in (("pre_event_minutes",pre_event_minutes),("post_event_minutes",post_event_minutes)):
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)) or value<0:
            raise ValueError(label+" must be a finite nonnegative number")

    calendar_source=None
    calendar_source_as_of=None
    calendar_complete=None
    calendar_max_source_age_seconds=None
    excluded_snapshot_reason=None
    if isinstance(events,dict):
        calendar_source=events.get("source")
        calendar_complete=events.get("complete")
        calendar_max_source_age_seconds=events.get("max_source_age_seconds")
        raw_source_time=events.get("source_as_of")
        if raw_source_time is not None:
            try:
                calendar_source_as_of=_utc(raw_source_time)
            except (TypeError,ValueError):
                calendar_source_as_of=None
        event_rows=events.get("events")
        if not isinstance(event_rows,list):
            event_rows=[]
            calendar_complete=False
            excluded_snapshot_reason="EVENT_ROWS_NOT_ARRAY"
        elif calendar_complete is not True:
            calendar_complete=False
            excluded_snapshot_reason="CALENDAR_SNAPSHOT_NOT_CONFIRMED_COMPLETE"
        else:
            excluded_snapshot_reason=None
    elif isinstance(events,list):
        excluded_snapshot_reason="CALENDAR_ENVELOPE_REQUIRED"
        calendar_complete=False
        event_rows=events
    elif events is None:
        event_rows=[]
        calendar_complete=False
    else:
        event_rows=[]
        calendar_complete=False

    rows=[];blockers=[];excluded=[]
    if excluded_snapshot_reason:
        excluded.append({"reason":excluded_snapshot_reason})
    if not event_rows:
        if not calendar_source or calendar_source_as_of is None or calendar_source_as_of>cutoff or calendar_complete is not True:
            excluded.append({"reason":"EMPTY_CALENDAR_WITHOUT_VALID_SNAPSHOT"})
        if isinstance(calendar_max_source_age_seconds,bool) or not isinstance(calendar_max_source_age_seconds,int) or calendar_max_source_age_seconds<=0:
            excluded.append({"reason":"MISSING_SOURCE_FRESHNESS_POLICY"})
        elif calendar_source_as_of is not None and (cutoff-calendar_source_as_of).total_seconds()>calendar_max_source_age_seconds:
            excluded.append({"reason":"STALE_CALENDAR_SOURCE_SNAPSHOT"})
    elif calendar_source_as_of is not None and calendar_source_as_of>cutoff:
        excluded.append({"reason":"FUTURE_CALENDAR_SOURCE_AS_OF"})

    for index,event in enumerate(event_rows):
        if not isinstance(event,dict):
            excluded.append({"index":index,"reason":"NOT_OBJECT"})
            continue
        event_id=str(event.get("event_id") or "")
        try:
            scheduled_at=_utc(event.get("scheduled_at"))
        except (TypeError,ValueError):
            excluded.append({"index":index,"event_id":event_id,"reason":"INVALID_EVENT_TIMESTAMP"})
            continue
        impact=str(event.get("impact","UNKNOWN")).upper()
        impact_rank={"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}.get(impact)
        if impact_rank is None:
            excluded.append({"index":index,"event_id":event_id,"reason":"UNKNOWN_IMPACT"})
            continue
        currencies=event.get("currencies")
        affected_assets=event.get("affected_assets")
        use_currency_scope=isinstance(currencies,(list,tuple)) and bool(currencies)
        scope_values=currencies if use_currency_scope else affected_assets
        scope_type="CURRENCY" if use_currency_scope else "ASSET"
        if instrument:
            if not isinstance(scope_values,(list,tuple)) or not scope_values or any(not isinstance(item,str) or not item.strip() for item in scope_values):
                excluded.append({"index":index,"event_id":event_id,"reason":"MISSING_OR_INVALID_INSTRUMENT_SCOPE"})
                continue
            instrument_key="".join(ch for ch in str(instrument).upper() if ch.isalnum())
            normalized_scope={str(item).strip().upper() for item in scope_values}
            if scope_type=="CURRENCY":
                if len(instrument_key)==6 and instrument_key.isalpha():
                    instrument_currencies={instrument_key[:3],instrument_key[3:]}
                    if not normalized_scope.intersection(instrument_currencies):
                        continue
                else:
                    excluded.append({"index":index,"event_id":event_id,"reason":"CURRENCY_SCOPE_CANNOT_BE_MAPPED_TO_INSTRUMENT"})
                    continue
            elif instrument_key not in normalized_scope and not any(instrument_key.startswith(item) for item in normalized_scope):
                continue
        if not event_id:
            excluded.append({"index":index,"reason":"MISSING_EVENT_ID"})
            continue
        source=event.get("source") or calendar_source
        if not source:
            excluded.append({"index":index,"event_id":event_id,"reason":"MISSING_SOURCE_PROVENANCE"})
            continue
        raw_source_time=event.get("source_as_of") or (calendar_source_as_of.isoformat() if calendar_source_as_of else None)
        try:
            source_as_of=_utc(raw_source_time)
        except (TypeError,ValueError):
            excluded.append({"index":index,"event_id":event_id,"reason":"MISSING_SOURCE_AS_OF"})
            continue
        if source_as_of>cutoff:
            excluded.append({"index":index,"event_id":event_id,"reason":"FUTURE_SOURCE_AS_OF"})
            continue
        max_source_age=event.get("max_source_age_seconds",calendar_max_source_age_seconds)
        if isinstance(max_source_age,bool) or not isinstance(max_source_age,int) or max_source_age<=0:
            excluded.append({"index":index,"event_id":event_id,"reason":"MISSING_SOURCE_FRESHNESS_POLICY"})
            continue
        source_age_seconds=(cutoff-source_as_of).total_seconds()
        if source_age_seconds>max_source_age:
            excluded.append({"index":index,"event_id":event_id,"reason":"STALE_SOURCE_SNAPSHOT"})
            continue

        minutes_until=(scheduled_at-cutoff).total_seconds()/60
        in_window=minutes_until<=pre_event_minutes and minutes_until>=-post_event_minutes
        eligible=impact_rank>=threshold
        status="IN_WINDOW" if in_window and eligible else "UPCOMING" if minutes_until>pre_event_minutes and eligible else "PAST_WINDOW" if minutes_until< -post_event_minutes and eligible else "LOWER_IMPACT"
        if in_window and eligible:
            blockers.append("EVENT_WINDOW:"+event_id)
        rows.append({
            "event_id":event_id,"name":str(event.get("name","")),"scheduled_at":scheduled_at.isoformat(),
            "window_start":(scheduled_at-timedelta(minutes=float(pre_event_minutes))).isoformat(),
            "window_end":(scheduled_at+timedelta(minutes=float(post_event_minutes))).isoformat(),
            "minutes_until_event":minutes_until,"impact":impact,"currencies_or_assets":scope_values,"scope_type":scope_type,
            "source":source,"source_as_of":source_as_of.isoformat(),
            "source_age_seconds":source_age_seconds,"max_source_age_seconds":max_source_age,"status":status,
            "window_applies":in_window and eligible,
        })

    rows.sort(key=lambda row:row["scheduled_at"])
    incomplete=bool(excluded)
    explicit_snapshot_valid=bool(
        calendar_source and calendar_source_as_of and calendar_source_as_of<=cutoff
        and calendar_complete is True
        and isinstance(calendar_max_source_age_seconds,int) and not isinstance(calendar_max_source_age_seconds,bool)
        and calendar_max_source_age_seconds>0
        and (cutoff-calendar_source_as_of).total_seconds()<=calendar_max_source_age_seconds
    )
    record_provenance_valid=bool(event_rows) and not excluded
    snapshot={
        "source":calendar_source,
        "source_as_of":calendar_source_as_of.isoformat() if calendar_source_as_of else None,
        "source_age_seconds":(cutoff-calendar_source_as_of).total_seconds() if calendar_source_as_of else None,
        "max_source_age_seconds":calendar_max_source_age_seconds,
        "complete":calendar_complete,
        "event_count_received":len(event_rows),
        "explicit_snapshot_valid":explicit_snapshot_valid,
        "record_level_provenance_valid":record_provenance_valid,
        "snapshot_valid":explicit_snapshot_valid or record_provenance_valid,
    }
    payload={
        "schema_version":"event-risk-window/0.2.0","instrument":instrument,"as_of":cutoff.isoformat(),
        "status":"BLOCKED" if blockers else "INCOMPLETE" if incomplete else "PASS",
        "events":rows,"blockers":sorted(set(blockers)),"excluded":excluded,"calendar_snapshot":snapshot,
        "policy":{"pre_event_minutes":pre_event_minutes,"post_event_minutes":post_event_minutes,"minimum_impact":minimum_impact},
        "limitations":[
            "Calendar data must be supplied by caller and verified; no data is fetched.",
            "An empty list without provider, source_as_of and explicit completeness is unknown data, not a clean calendar.",
            "Provider snapshot age must be below an explicit source-specific max_source_age_seconds policy; no universal stale threshold is invented.",
            "Instrument matching requires explicit currency/asset scope; six-character FX symbols match their base/quote currencies, while non-FX assets require exact/prefix asset identifiers.",
            "A blocked event window is a review constraint, not a market forecast or order-control.",
            "No surprise, consensus, revision, or historical event-response model is included.",
        ],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    payload["event_risk_hash"]=_hash(payload)
    return payload
