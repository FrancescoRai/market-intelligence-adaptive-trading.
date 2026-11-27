"""Auditable corpus coverage audit for the planned 86-document PDF collection."""
from __future__ import annotations
import json
from pathlib import Path
EXPECTED_DOCUMENTS=86
def audit_pdf_manifest(manifest_path, *, expected_documents=EXPECTED_DOCUMENTS):
 p=Path(manifest_path)
 if not p.is_file():return {"status":"BLOCKED","reason":"MANIFEST_MISSING","manifest_path":str(p),"expected_documents":expected_documents}
 try:data=json.loads(p.read_text(encoding="utf-8"))
 except Exception:return {"status":"BLOCKED","reason":"MANIFEST_UNREADABLE","manifest_path":str(p)}
 docs=data.get("documents")
 if not isinstance(docs,list):return {"status":"BLOCKED","reason":"DOCUMENT_LIST_INVALID"}
 seen=set();duplicate=[];pages=0;extracted=0;ocr=0;unreadable=0;missing_hash=0
 for d in docs:
  if not isinstance(d,dict):continue
  key=d.get("sha256")
  if key in seen:duplicate.append(key)
  seen.add(key)
  if not isinstance(key,str) or len(key)!=64:missing_hash+=1
  pages+=int(d.get("page_count") or 0)
  extracted+=int(d.get("extracted_pages") or 0)
  ocr+=int(d.get("ocr_required_pages") or 0)
  unreadable+=int(d.get("status")=="UNREADABLE")
 count=len(docs);issues=[]
 if count!=expected_documents:issues.append("DOCUMENT_COUNT_MISMATCH")
 if duplicate:issues.append("DUPLICATE_HASHES")
 if unreadable:issues.append("UNREADABLE_DOCUMENTS")
 if missing_hash:issues.append("INVALID_HASHES")
 if ocr:issues.append("OCR_QUEUE_NONEMPTY")
 return {"status":"INCOMPLETE" if issues else "COVERAGE_REPORTED","expected_documents":expected_documents,
 "actual_documents":count,"document_count_delta":count-expected_documents,"total_pages":pages,
 "extracted_pages":extracted,"ocr_required_pages":ocr,"unreadable_documents":unreadable,
 "invalid_hash_documents":missing_hash,"duplicate_hashes":sorted(set(duplicate)),
 "issues":issues,"manifest_hash":data.get("manifest_hash"),
 "note":"Coverage audit only; does not certify extraction accuracy or reviewed methodology knowledge."}
