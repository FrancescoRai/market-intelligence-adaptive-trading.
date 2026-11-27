"""Verify persisted runtime packets: integrity, identity and hash consistency."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def verify_runtime_packet_file(path):
 p=Path(path);issues=[]
 try:packet=json.loads(p.read_text(encoding="utf-8"))
 except Exception as exc:return {"path":str(p),"status":"INVALID","issues":["JSON_READ_ERROR:"+type(exc).__name__],"execution_authorized":False}
 if not isinstance(packet,dict):return {"path":str(p),"status":"INVALID","issues":["PACKET_NOT_OBJECT"],"execution_authorized":False}
 claimed=packet.get("packet_hash")
 if not isinstance(claimed,str) or len(claimed)!=64:issues.append("PACKET_HASH_MISSING_OR_INVALID")
 else:
  core={k:v for k,v in packet.items() if k!="packet_hash"}
  try:actual=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
  except Exception as exc:issues.append("CANONICALIZATION_FAILED:"+type(exc).__name__)
  else:
   if actual!=claimed:issues.append("PACKET_HASH_MISMATCH")
   if p.stem!=claimed:issues.append("FILENAME_HASH_MISMATCH")
 if not isinstance(packet.get("schema_version"),str) or not packet.get("schema_version"):issues.append("SCHEMA_VERSION_MISSING")\n if not isinstance(packet.get("instrument"),str) or not packet.get("instrument").strip():issues.append("INSTRUMENT_MISSING")\n if not isinstance(packet.get("as_of"),str) or not packet.get("as_of"):issues.append("AS_OF_MISSING")\n else:\n  try:\n   from datetime import datetime\n   dt=datetime.fromisoformat(packet["as_of"].replace("Z","+00:00"))\n   if dt.tzinfo is None or dt.utcoffset() is None:issues.append("AS_OF_NOT_TIMEZONE_AWARE")\n  except (TypeError,ValueError):issues.append("AS_OF_INVALID")\n if packet.get("execution_authorized") is not False:issues.append("EXECUTION_FLAG_NOT_FALSE")
 if packet.get("order_submission_allowed") is not False:issues.append("ORDER_FLAG_NOT_FALSE")
 return {"path":str(p),"instrument":packet.get("instrument"),"as_of":packet.get("as_of"),"packet_hash":claimed,"status":"PASS" if not issues else "INVALID","issues":issues,"execution_authorized":False}
def verify_runtime_packet_archive(root):
 p=Path(root);files=sorted(p.glob("*.json")) if p.exists() else []
 results=[verify_runtime_packet_file(x) for x in files]\n return {"schema_version":"runtime-packet-archive-audit/0.1.0","root":str(p),"file_count":len(files),"status":"EMPTY" if not files else "PASS" if all(x["status"]=="PASS" for x in results) else "INVALID","results":results,"execution_authorized":False}
