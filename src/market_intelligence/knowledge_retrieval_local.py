"""Small deterministic retrieval over locally extracted document/evidence JSON files."""
from __future__ import annotations
import json,re
from pathlib import Path

def _tokens(text):return set(re.findall(r"[a-zA-Z0-9_+-]{2,}",text.lower()))
def retrieve_local_knowledge(query,*,root,limit=12,as_of=None):
 root=Path(root); q=_tokens(query); results=[]
 if not root.exists():return {"status":"EMPTY","items":[],"reason":"KNOWLEDGE_ROOT_NOT_FOUND"}
 for path in root.rglob("*.json"):
  try:data=json.loads(path.read_text(encoding="utf-8"))
  except Exception:continue
  candidates=data if isinstance(data,list) else data.get("records",data.get("evidence",data.get("items",data.get("pages",[])))) if isinstance(data,dict) else []
  if not isinstance(candidates,list):continue
  for item in candidates:
   if not isinstance(item,dict):continue
   text=str(item.get("text",item.get("content",""))); tokens=_tokens(text); score=len(q&tokens)
   if score<=0:continue
   available=item.get("available_at") or item.get("processed_at")
   if as_of and available and available>as_of:continue
   results.append({**item,"retrieval_score":score,"retrieval_method":"LEXICAL_OVERLAP","retrieved_from":str(path)})
 results.sort(key=lambda x:(-x["retrieval_score"],str(x.get("document_id","")),int(x.get("page_start",0) or 0)))
 return {"status":"FOUND" if results else "NO_MATCH","items":results[:max(1,min(int(limit),100))],"query":" ".join(sorted(q)),"method":"DETERMINISTIC_LEXICAL_NOT_SEMANTIC","limitations":["No embeddings/vector search or semantic entailment is performed.","Extraction quality and provenance are inherited from source records."]}
