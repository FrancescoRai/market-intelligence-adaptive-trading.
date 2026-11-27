"""Append-only, auditable NO-TRADE episode ledger."""
import json,hashlib
from pathlib import Path
SCHEMA="no-trade-episode/0.1.0"
def _canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def record_episode(*,instrument,session_id,as_of,reason,context_refs=(),missed_opportunity_review=None,reviewed_at=None):
 if not instrument or not session_id or not as_of or not reason:raise ValueError("episode identity, cutoff and reason required")
 p={"schema_version":SCHEMA,"instrument":instrument,"session_id":session_id,"as_of":as_of,"reason":reason,
    "context_refs":list(context_refs),"missed_opportunity_review":missed_opportunity_review,"reviewed_at":reviewed_at}
 p["episode_id"]=hashlib.sha256(_canon(p).encode()).hexdigest()
 return p
def append_episode(directory,episode):
 if episode.get("schema_version")!=SCHEMA:raise ValueError("invalid schema")
 path=Path(directory)/"no_trade_episodes.jsonl";path.parent.mkdir(parents=True,exist_ok=True);line=_canon(episode)
 if path.exists() and any(json.loads(x).get("episode_id")==episode["episode_id"] for x in path.read_text(encoding="utf-8").splitlines() if x.strip()):
  return {"status":"DUPLICATE","episode_id":episode["episode_id"]}
 with path.open("a",encoding="utf-8") as f:f.write(line+"\n")
 return {"status":"APPENDED","episode_id":episode["episode_id"]}
def list_episodes(directory):
 path=Path(directory)/"no_trade_episodes.jsonl"
 if not path.exists():return []
 return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
