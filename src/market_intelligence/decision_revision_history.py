"""Summarize append-only decision revision events without rewriting parent decisions."""
from __future__ import annotations
from datetime import datetime, timezone

SCHEMA="decision-revision-history/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timezone-aware timestamp required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def compare_decision_revisions(revisions,*,as_of=None):
    if not isinstance(revisions,list):
        raise ValueError("revisions must be a list")
    cutoff=_utc(as_of) if as_of is not None else None
    ordered=[];skipped=[]
    for row in revisions:
        if not isinstance(row,dict):
            skipped.append({"reason":"REVISION_NOT_OBJECT"});continue
        try: stamp=_utc(row.get("revision_at"))
        except (TypeError,ValueError):
            skipped.append({"revision_id":row.get("revision_id"),"reason":"INVALID_REVISION_TIMESTAMP"});continue
        if cutoff is not None and stamp>cutoff:
            skipped.append({"revision_id":row.get("revision_id"),"reason":"AFTER_CUTOFF"});continue
        ordered.append((stamp,row))
    ordered.sort(key=lambda item:(item[0],str(item[1].get("decision_id")),str(item[1].get("revision_id"))))
    rows=[]
    for stamp,row in ordered:
        snapshot=row.get("proposed_snapshot") if isinstance(row.get("proposed_snapshot"),dict) else {}
        rows.append({
            "revision_id":row.get("revision_id"),"decision_id":row.get("decision_id"),
            "instrument":row.get("instrument"),"revision_at":stamp.isoformat(),
            "reason":row.get("revision_reason"),
            "changed_fields":sorted(set(row.get("changed_fields",[]))) if isinstance(row.get("changed_fields"),list) else [],
            "previous_payload_sha256":row.get("previous_payload_sha256"),
            "proposed_payload_sha256":row.get("proposed_payload_sha256"),
            "proposed_decision_type":snapshot.get("decision_type"),
            "proposed_risk_status":(snapshot.get("risk_assessment") or {}).get("status") if isinstance(snapshot.get("risk_assessment"),dict) else None,
            "original_immutable_record_preserved":True,
        })
    return {
        "schema_version":SCHEMA,"revision_count":len(rows),"records":rows,"skipped":skipped,
        "interpretation":"APPEND_ONLY_REPLAY_REVISION_HISTORY",
        "limitations":["A revision is a later observation, not an overwrite or automatic supersession.",
            "Changed fields are descriptive; they do not prove which assessment was correct.",
            "Revisions do not represent execution or broker state."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
