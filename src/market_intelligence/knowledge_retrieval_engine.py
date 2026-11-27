"""Grounded lexical knowledge retrieval over extracted PDF chunks; citations point to source pages."""
from __future__ import annotations
import json, re, hashlib
from pathlib import Path
SCHEMA="knowledge-retrieval/0.1.0"
def _terms(s):
    return [x for x in re.findall(r"[a-zA-Z0-9_+-]{2,}",str(s).lower())]
def retrieve_knowledge(index_dir, *, query="", methodologies=(), tags=(), limit=10):
    if not 1<=limit<=100: raise ValueError("limit must be 1..100")
    path=Path(index_dir)/"chunks.jsonl"
    if not path.exists(): return {"schema_version":SCHEMA,"status":"INDEX_MISSING","results":[]}
    q=set(_terms(query)); meth=[str(x).lower() for x in methodologies]; tag_terms=[str(x).lower() for x in tags]
    results=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        try:c=json.loads(line)
        except Exception:continue
        text=str(c.get("text","")); low=text.lower(); fname=str(c.get("filename",""))
        # Only page-grounded chunks with source identity can be returned.
        if not c.get("document_sha256") or not isinstance(c.get("page_start"),int):continue
        if meth and not any(m in low or m in fname.lower() for m in meth):continue
        if tag_terms and not all(t in low for t in tag_terms):continue
        tokens=set(_terms(text)); hits=q&tokens
        if q and not hits:continue
        score=len(hits)+sum(1.5 for term in q if term in low)
        if not q:score=0
        result={k:c.get(k) for k in ("chunk_id","document_id","filename","document_sha256","page_start","page_end","text","text_sha256","review_status")}
        result["score"]=round(score,3);result["matched_terms"]=sorted(hits)
        result["citation"]={"filename":fname,"page_start":c["page_start"],"page_end":c.get("page_end",c["page_start"]),"document_sha256":c["document_sha256"]}
        results.append(result)
    results.sort(key=lambda x:(-x["score"],x["filename"],x["page_start"],x.get("chunk_id","")))
    results=results[:limit]
    payload={"schema_version":SCHEMA,"status":"LEXICAL_RANKED","query":query,"count":len(results),"results":results,
      "limitations":["Lexical ranking only, not semantic embeddings.","Extracted text is unreviewed; validate citations against the original PDF."]}
    payload["retrieval_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    return payload
def retrieve_rule_cards(cards, *, methodologies=(), tags=(), status="REVIEWED", limit=20):
    meth={str(x).lower() for x in methodologies}; tagset={str(x).lower() for x in tags}
    out=[]
    for c in cards:
        if status and c.get("review_status")!=status:continue
        if meth and str(c.get("methodology","")).lower() not in meth:continue
        ctags={str(t).lower() for t in c.get("tags",[])}
        if tagset and not tagset.issubset(ctags):continue
        out.append(c)
    return {"count":len(out[:limit]),"cards":out[:limit],"status":"FILTERED_RULE_CARD_LOOKUP"}
