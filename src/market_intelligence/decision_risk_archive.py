"""A-310 append-only archive of decision/risk bridge packets."""
from __future__ import annotations
import hashlib,json,os
from pathlib import Path
def _canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def persist_bridge(root,packet):
 if not isinstance(packet,dict):raise ValueError("bridge packet must be object")\n field="bridge_hash" if isinstance(packet.get("bridge_hash"),str) else "packet_hash" if isinstance(packet.get("packet_hash"),str) else None\n if field is None:raise ValueError("bridge packet hash required")
 body=dict(packet);h=body.pop(field)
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
 p=Path(path);v=json.loads(p.read_text(encoding="utf-8"));h=v.get("bridge_hash") or v.get("packet_hash")
 body=dict(v);body.pop("bridge_hash",None)
 if not isinstance(h,str) or hashlib.sha256(_canon(body).encode()).hexdigest()!=h:raise ValueError("bridge integrity failure")
 return v
