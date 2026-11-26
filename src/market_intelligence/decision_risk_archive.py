"""Immutable archive of decision/risk bridge packets."""
from __future__ import annotations
import hashlib,json,os
from pathlib import Path
def _canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def _hash_field(packet):
 if isinstance(packet.get("bridge_hash"),str):return "bridge_hash"
 if isinstance(packet.get("packet_hash"),str):return "packet_hash"
 raise ValueError("bridge packet hash required")
def persist_bridge(root,packet):
 if not isinstance(packet,dict):raise ValueError("bridge packet must be object")
 field=_hash_field(packet);body=dict(packet);h=body.pop(field)
 if hashlib.sha256(_canon(body).encode()).hexdigest()!=h:raise ValueError("bridge hash integrity mismatch")
 p=Path(root)/f"{h}.json";p.parent.mkdir(parents=True,exist_ok=True);data=_canon(packet)+"\n"
 if p.exists():
  if p.read_text(encoding="utf-8")!=data:raise FileExistsError("immutable bridge conflict")
  return {"path":str(p),"created":False,"hash":h}
 tmp=p.with_suffix(".tmp")
 with tmp.open("xb") as f:f.write(data.encode());f.flush();os.fsync(f.fileno())
 try:tmp.replace(p)
 except OSError:
  if p.exists() and p.read_text(encoding="utf-8")==data:tmp.unlink(missing_ok=True)
  else:raise
 return {"path":str(p),"created":True,"hash":h}
def load_bridge(path):
 p=Path(path);v=json.loads(p.read_text(encoding="utf-8"));field=_hash_field(v);h=v[field];body=dict(v);body.pop(field)
 if hashlib.sha256(_canon(body).encode()).hexdigest()!=h:raise ValueError("bridge integrity failure")
 return v
