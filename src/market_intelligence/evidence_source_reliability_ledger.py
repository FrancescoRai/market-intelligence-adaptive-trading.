"""Evidence-source metadata ledger; no self-updating reliability or trading weights."""
import hashlib,json
SCHEMA="evidence-source-ledger/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def build_source_ledger(evidence,*,as_of):
 rows=[]
 for e in evidence or []:
  if not isinstance(e,dict) or str(e.get("available_at",""))>str(as_of):continue
  rows.append({"source_id":e.get("source_id"),"source_family":e.get("source_family",e.get("source_group")),"methodology":e.get("methodology"),"available_at":e.get("available_at"),"quality_flags":sorted(set(e.get("quality_flags",[]))),"source_digest":_hash(e)})
 rows.sort(key=lambda x:(str(x.get("source_family")),str(x.get("source_id")),str(x.get("available_at"))))
 p={"schema_version":SCHEMA,"as_of":as_of,"record_count":len(rows),"records":rows,"purpose":"PROVENANCE_AND_QUALITY_AUDIT","limitations":["This records source metadata and quality flags, not source performance or trust scores.","No adaptive weighting or execution influence."]}
 p["ledger_hash"]=_hash(p);return p
