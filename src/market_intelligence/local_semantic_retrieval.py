"""Optional offline semantic retrieval through a locally hosted Ollama embeddings API.

The index is immutable/content-addressed and carries chunk provenance. No remote
endpoint is permitted by default; only loopback URLs are accepted.
"""
from __future__ import annotations
import hashlib, json, math, urllib.request
from pathlib import Path

def _loopback(endpoint):
    return endpoint.startswith("http://127.0.0.1:") or endpoint.startswith("http://localhost:") or endpoint.startswith("http://[::1]:")

def embed_local(text, *, model, endpoint="http://127.0.0.1:11434/api/embed", timeout=60):
    if not _loopback(endpoint): raise ValueError("LOCAL_LOOPBACK_ENDPOINT_REQUIRED")
    body=json.dumps({"model":model,"input":text}).encode()
    req=urllib.request.Request(endpoint,data=body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=max(5,int(timeout))) as response: payload=json.loads(response.read().decode())
    vectors=payload.get("embeddings") or []
    if not vectors or not isinstance(vectors[0],list): raise ValueError("EMBEDDING_RESPONSE_INVALID")
    return [float(x) for x in vectors[0]]

def _cosine(a,b):
    if len(a)!=len(b) or not a:return 0.0
    dot=sum(x*y for x,y in zip(a,b)); na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(y*y for y in b))
    return dot/(na*nb) if na and nb else 0.0

def build_embedding_index(records, *, model, endpoint="http://127.0.0.1:11434/api/embed", index_path, timeout=60):
    items=[]; skipped=0
    for record in records:
        if not isinstance(record,dict) or not str(record.get("text","")).strip(): skipped+=1; continue
        vector=embed_local(record["text"],model=model,endpoint=endpoint,timeout=timeout)
        item={k:record.get(k) for k in ("evidence_id","document_id","title","concept_id","page_start","page_end","source_sha256","verified","text")}
        item["embedding"]=vector;items.append(item)
    payload={"schema_version":"local-embedding-index/0.1.0","embedding_model":model,"record_count":len(items),"skipped_count":skipped,"records":items,"endpoint_mode":"LOOPBACK_ONLY","execution_authorized":False}
    payload["index_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    target=Path(index_path);target.parent.mkdir(parents=True,exist_ok=True);encoded=json.dumps(payload,indent=2,ensure_ascii=False)+"\n"
    if target.exists(): raise FileExistsError("embedding index destination already exists; choose a new path")
    target.write_text(encoded,encoding="utf-8")
    return {"status":"INDEXED","record_count":len(items),"skipped_count":skipped,"index_hash":payload["index_hash"],"index_path":str(target)}

def retrieve_semantic(query, *, index_path, model, endpoint="http://127.0.0.1:11434/api/embed", limit=8, timeout=60):
    index=json.loads(Path(index_path).read_text(encoding="utf-8"))
    claimed=index.get("index_hash"); canonical={k:v for k,v in index.items() if k!="index_hash"}
    actual=hashlib.sha256(json.dumps(canonical,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    if claimed!=actual: return {"status":"BLOCKED","reason":"INDEX_HASH_MISMATCH","items":[]}
    if index.get("embedding_model")!=model: return {"status":"BLOCKED","reason":"EMBEDDING_MODEL_MISMATCH","items":[]}
    q=embed_local(query,model=model,endpoint=endpoint,timeout=timeout);scored=[]
    for item in index.get("records",[]):
        score=_cosine(q,item.get("embedding",[]));scored.append({**item,"semantic_score":score,"retrieval_method":"LOCAL_EMBEDDING_COSINE"})
    scored.sort(key=lambda x:(-x["semantic_score"],str(x.get("document_id","")),int(x.get("page_start") or 0)))
    return {"status":"FOUND" if scored else "EMPTY","items":scored[:max(1,min(int(limit),50))],"model":model,"execution_authorized":False,"limitations":["Cosine similarity is retrieval relevance, not source validity, causality, signal quality or predictive probability."]}
