"""Machine-readable methodology evidence catalog with status separation."""
from __future__ import annotations
import json,hashlib
from pathlib import Path
STATUS={"UNCLASSIFIED","CANDIDATE","REVIEWED","VALIDATED","REJECTED","CONFLICTING"}
def append_catalog_record(root,record):
 if not isinstance(record,dict):raise ValueError("record must be object")
 required=("document_id","evidence_id","concept_id","claim","page_start","source_sha256")
 if any(k not in record for k in required):raise ValueError("catalog provenance fields missing")
 status=record.get("status","UNCLASSIFIED")
 if status not in STATUS:raise ValueError("invalid evidence status")
 item={**record,"status":status,"catalog_schema":"methodology-evidence/0.1.0","execution_authorized":False}
 item["record_hash"]=hashlib.sha256(json.dumps(item,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str).encode()).hexdigest()
 path=Path(root);path.mkdir(parents=True,exist_ok=True);file=path/(item["record_hash"]+".json");encoded=json.dumps(item,ensure_ascii=False,indent=2,sort_keys=True)+"\\n"
 if file.exists() and file.read_text(encoding="utf-8")!=encoded:raise FileExistsError("immutable evidence record collision")
 if not file.exists():file.write_text(encoded,encoding="utf-8")
 return {"status":"RECORDED","record_hash":item["record_hash"],"path":str(file)}

def catalog_status_summary(root):
 counts={s:0 for s in STATUS};records=0
 for file in (Path(root).glob("*.json") if Path(root).exists() else []):
  try:item=json.loads(file.read_text(encoding="utf-8"))
  except Exception:continue
  status=item.get("status");
  if status in counts:counts[status]+=1;records+=1
 return {"schema_version":"methodology-catalog-summary/0.1.0","records":records,"by_status":counts,"limitations":["Evidence claims remain distinct from verified methodology rules.","Catalog does not automatically authorize strategy execution."]}
