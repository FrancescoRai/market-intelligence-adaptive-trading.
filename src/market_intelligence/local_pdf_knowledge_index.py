"""Build a deterministic page/chunk index from PDF registry JSON outputs."""
from __future__ import annotations
import hashlib,json,re
from pathlib import Path

def _terms(text):return sorted(set(re.findall(r"[a-zA-Z0-9_+-]{2,}",text.lower())))
def build_local_pdf_knowledge_index(*,registry_root,index_path,chunk_chars=1800,overlap=180):
 root=Path(registry_root); records=[]; warnings=[]
 if not root.exists():return {"status":"BLOCKED","reason":"REGISTRY_ROOT_MISSING","records":0,"index_path":str(index_path)}
 for path in sorted(root.rglob("*.json")):
  try:data=json.loads(path.read_text(encoding="utf-8"))
  except Exception as e:warnings.append({"path":str(path),"reason":"JSON_READ_FAILED","type":type(e).__name__});continue
  if not isinstance(data,dict) or not isinstance(data.get("pages"),list):continue
  docid=str(data.get("source_id") or data.get("sha256") or path.stem);title=str(data.get("title") or path.stem)
  for page in data["pages"]:
   if not isinstance(page,dict):continue
   text=str(page.get("text") or "").strip();pn=page.get("page_number")
   if not text:continue
   start=0;chunk_no=0
   while start<len(text):
    end=min(len(text),start+max(300,int(chunk_chars)));chunk=text[start:end]
    rec={"evidence_id":hashlib.sha256(f"{docid}:{pn}:{chunk_no}:{chunk}".encode()).hexdigest(),"document_id":docid,"title":title,"kind":"CONCEPT_CANDIDATE","concept_id":"UNCLASSIFIED","text":chunk,"page_start":pn,"page_end":pn,"verified":False,"source_sha256":data.get("sha256"),"source_file":data.get("file_name"),"extraction_method":data.get("extraction_method"),"extraction_status":page.get("status"),"terms":_terms(chunk),"chunk_index":chunk_no,"chunk_chars":len(chunk)}
    records.append(rec);chunk_no+=1
    if end==len(text):break
    start=max(start+1,end-max(0,int(overlap)))
 payload={"schema_version":"local-pdf-evidence-index/0.1.0","registry_root":str(root.resolve()),"document_count":len({r["document_id"] for r in records}),"evidence_count":len(records),"records":records,"warnings":warnings,"limitations":["Text-only index. OCR-needed pages remain absent until OCR is run.","Extracted chunks are unverified and not methodology rules until human/AI-assisted review with source provenance.","This is lexical retrieval support, not semantic understanding or signal generation."]}
 target=Path(index_path);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
 return {"status":"INDEXED","document_count":payload["document_count"],"evidence_count":payload["evidence_count"],"warnings":warnings,"index_path":str(target)}
