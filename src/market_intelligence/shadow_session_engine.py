"""A-307: immutable shadow-session lifecycle ledger (review-only)."""
from __future__ import annotations
import hashlib, json, os\nfrom datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = "shadow-session/0.1.0"
STATES = {"CREATED", "RUNNING", "PAUSED", "CLOSED", "ABORTED"}

def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def _id(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value)>160 or any(c in value for c in "/\\\\"):
        raise ValueError(f"invalid {name}")
    return value.strip()

def _atomic_write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data=_canonical(payload)+b"\n"
    if path.exists():
        if path.read_bytes()!=data: raise FileExistsError(f"immutable record conflict: {path}")
        return
    temp=path.with_suffix(path.suffix+".tmp")
    with temp.open("xb") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    try: temp.replace(path)
    except OSError:
        if path.exists() and path.read_bytes()==data: temp.unlink(missing_ok=True); return
        raise

def _record_hash(record: dict) -> str:
    unhashed=dict(record); unhashed.pop("record_hash",None)
    return hashlib.sha256(_canonical(unhashed)).hexdigest()

def validate_event(event: dict) -> dict:
    if not isinstance(event,dict): raise ValueError("event must be object")
    required=("event_id","session_id","instrument","event_type","occurred_at","recorded_at","payload")
    if any(k not in event for k in required): raise ValueError("event missing required fields")
    e=dict(event)
    e["event_id"]=_id(e["event_id"],"event_id");e["session_id"]=_id(e["session_id"],"session_id")
    e["instrument"]=_id(e["instrument"],"instrument").upper()
    if e["event_type"] not in {"START","PAUSE","RESUME","CHECKPOINT","CLOSE","ABORT"}: raise ValueError("unsupported event_type")
    for k in ("occurred_at","recorded_at"):
        _id(e[k],k)
    if not isinstance(e["payload"],dict): raise ValueError("payload must be object")
    e["schema_version"]="shadow-session-event/0.1.0"
    e["execution_authorized"]=False
    e["record_hash"]=_record_hash(e)
    return e

def append_event(root: str|Path, event: dict) -> Path:
    e=validate_event(event); p=Path(root)/e["instrument"]/e["session_id"]/f"{e['event_id']}.json"
    _atomic_write(p,e); return p

def load_events(root: str|Path, *, instrument: str, session_id: str) -> list[dict]:
    directory=Path(root)/instrument.upper()/_id(session_id,"session_id")
    if not directory.exists(): return []
    events=[]
    for p in directory.glob("*.json"):
        e=json.loads(p.read_text(encoding="utf-8"))
        if validate_event({k:v for k,v in e.items() if k not in {"schema_version","execution_authorized","record_hash"}})!=e:
            raise ValueError(f"event normalization/hash mismatch: {p}")
        events.append(e)
    events.sort(key=lambda e:(_timestamp(e["occurred_at"],"occurred_at"),_timestamp(e["recorded_at"],"recorded_at"),e["event_id"]))\n    recorded=[_timestamp(e["recorded_at"],"recorded_at") for e in events]\n    if any(recorded[i]>recorded[i+1] for i in range(len(recorded)-1)):\n        raise ValueError("recorded_at ordering contradicts chronological event order")
    return events

def derive_session_state(events: list[dict]) -> dict:
    state="CREATED"; last=None; blockers=[]
    for e in events:
        t=e["event_type"]
        if t=="START":
            if state not in {"CREATED"}: blockers.append("START_NOT_ALLOWED_FROM_STATE")
            else: state="RUNNING"
        elif t=="PAUSE":
            if state!="RUNNING": blockers.append("PAUSE_NOT_ALLOWED_FROM_STATE")
            else: state="PAUSED"
        elif t=="RESUME":
            if state!="PAUSED": blockers.append("RESUME_NOT_ALLOWED_FROM_STATE")
            else: state="RUNNING"
        elif t=="CHECKPOINT":
            if state not in {"RUNNING","PAUSED"}: blockers.append("CHECKPOINT_NOT_ALLOWED_FROM_STATE")
        elif t=="CLOSE":
            if state not in {"RUNNING","PAUSED"}: blockers.append("CLOSE_NOT_ALLOWED_FROM_STATE")
            else: state="CLOSED"
        elif t=="ABORT":
            if state in {"CLOSED","ABORTED"}: blockers.append("ABORT_NOT_ALLOWED_FROM_TERMINAL_STATE")
            else: state="ABORTED"
        last=e
    return {"state":state,"event_count":len(events),"last_event_id":last.get("event_id") if last else None,"blockers":sorted(set(blockers)),"execution_authorized":False}

def build_session_review(root: str|Path, *, instrument: str, session_id: str) -> dict:
    events=load_events(root,instrument=instrument,session_id=session_id)
    state=derive_session_state(events)
    payload={"schema_version":SCHEMA,"instrument":instrument.upper(),"session_id":session_id,"events":events,"state_review":state,"review_only":True,"execution_authorized":False,"limitations":["State is derived from declared events; it is not proof of market-data completeness or broker execution.","No orders are placed or reconciled by this ledger."]}
    payload["review_hash"]=hashlib.sha256(_canonical(payload)).hexdigest()
    return payload
