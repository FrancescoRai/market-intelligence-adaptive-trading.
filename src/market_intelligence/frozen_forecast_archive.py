"""Append-only immutable forecast snapshot archive."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from datetime import datetime
SCHEMA="frozen-forecast/0.1.0"
def _canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def freeze_forecast(*,instrument,issued_at,information_cutoff,horizons,scenarios,evidence_ids=(),knowledge_refs=(),no_trade=False,reason=None):
    issued=datetime.fromisoformat(issued_at.replace("Z","+00:00")); cutoff=datetime.fromisoformat(information_cutoff.replace("Z","+00:00"))
    if issued.tzinfo is None or cutoff.tzinfo is None:raise ValueError("timestamps must be timezone-aware")
    if cutoff>issued:raise ValueError("information cutoff cannot be after issue time")
    if not instrument or not horizons:raise ValueError("instrument and horizons required")
    if no_trade and not reason:raise ValueError("no_trade requires reason")
    packet={"schema_version":SCHEMA,"instrument":instrument,"issued_at":issued.isoformat(),"information_cutoff":cutoff.isoformat(),
       "horizons":horizons,"scenarios":scenarios,"evidence_ids":sorted(set(evidence_ids)),
       "knowledge_refs":list(knowledge_refs),"no_trade":bool(no_trade),"no_trade_reason":reason,
       "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    packet["forecast_id"]=hashlib.sha256(_canon(packet).encode()).hexdigest()
    return packet
def persist_frozen_forecast(directory,packet):
    if packet.get("schema_version")!=SCHEMA or not packet.get("forecast_id"):raise ValueError("invalid forecast packet")
    base=Path(directory);base.mkdir(parents=True,exist_ok=True);path=base/(packet["forecast_id"]+".json");payload=_canon(packet)+"\n"
    if path.exists():
        if path.read_text(encoding="utf-8")!=payload:raise RuntimeError("forecast ID collision/corruption")
        return {"status":"ALREADY_EXISTS","path":str(path),"forecast_id":packet["forecast_id"]}
    tmp=path.with_suffix(".tmp");tmp.write_text(payload,encoding="utf-8");tmp.replace(path)
    return {"status":"PERSISTED_IMMUTABLE","path":str(path),"forecast_id":packet["forecast_id"]}
