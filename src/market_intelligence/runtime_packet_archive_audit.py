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
 if packet.get("execution_authorized") is not False:issues.append("EXECUTION_FLAG_NOT_FALSE")
 if packet.get("order_submission_allowed") is not False:issues.append("ORDER_FLAG_NOT_FALSE")
 return {"path":str(p),"instrument":packet.get("instrument"),"as_of":packet.get("as_of"),"packet_hash":claimed,"status":"PASS" if not issues else "INVALID","issues":issues,"execution_authorized":False}
def verify_runtime_packet_archive(root):
 p=Path(root);files=sorted(p.glob("*.json")) if p.exists() else []
 return {"schema_version":"runtime-packet-archive-audit/0.1.0","root":str(p),"file_count":len(files),"status":"EMPTY" if not files else "PASS" if all(verify_runtime_packet_file(x)["status"]=="PASS" for x in files) else "INVALID","results":[verify_runtime_packet_file(x) for x in files],"execution_authorized":False}
