"""Offline PDF corpus ingestion, stable page chunks and auditable OCR queue.
Text is extraction output, not verified knowledge. No network or model calls.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from datetime import datetime, timezone

SCHEMA="pdf-corpus-ingestion/0.1.0"
def _canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def _hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def _chunk_text(text, *, max_chars=1200, overlap=150):
    if max_chars<200 or overlap<0 or overlap>=max_chars: raise ValueError("invalid chunk bounds")
    text=text.strip()
    if not text:return []
    chunks=[]; start=0
    while start<len(text):
        end=min(len(text),start+max_chars)
        if end<len(text):
            boundary=text.rfind("\n",start+max_chars//2,end)
            if boundary>start: end=boundary
        part=text[start:end].strip()
        if part:chunks.append(part)
        if end>=len(text):break
        start=max(start+1,end-overlap)
    return chunks
def ingest_pdf_corpus(directory, output_dir, *, max_chars=1200, overlap=150):
    root=Path(directory); out=Path(output_dir)
    if not root.is_dir(): raise FileNotFoundError(root)
    files=sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower()==".pdf")
    try: from pypdf import PdfReader
    except ImportError as exc: raise RuntimeError("Install pypdf (pip install pypdf) to extract PDFs") from exc
    out.mkdir(parents=True,exist_ok=True); records=[]; chunks=[]
    for path in files:
        raw=path.read_bytes(); doc_hash=hashlib.sha256(raw).hexdigest(); doc_id=doc_hash[:20]
        try:
            reader=PdfReader(str(path)); page_count=len(reader.pages); page_records=[]; extracted=0
            for page_no,page in enumerate(reader.pages,1):
                text=(page.extract_text() or "").strip()
                if text: extracted+=1
                page_records.append({"page":page_no,"text":text,"status":"EXTRACTED" if text else "OCR_REQUIRED","chars":len(text)})
            status="EXTRACTED" if extracted==page_count else ("PARTIAL" if extracted else "OCR_REQUIRED")
            rec={"schema_version":SCHEMA,"document_id":doc_id,"filename":path.name,"relative_path":str(path.relative_to(root)),
                 "sha256":doc_hash,"page_count":page_count,"extracted_pages":extracted,"ocr_required_pages":page_count-extracted,
                 "status":status,"extraction_method":"pypdf","processed_at":datetime.now(timezone.utc).isoformat(),"pages":page_records}
            for pg in page_records:
                for ix,part in enumerate(_chunk_text(pg["text"],max_chars=max_chars,overlap=overlap)):
                    chunk_id=_hash(f"{doc_hash}:{pg['page']}:{ix}:{part}")[:24]
                    chunks.append({"chunk_id":chunk_id,"document_id":doc_id,"document_sha256":doc_hash,
                      "filename":path.name,"page_start":pg["page"],"page_end":pg["page"],"chunk_index":ix,
                      "text":part,"text_sha256":_hash(part),"review_status":"UNREVIEWED","extraction_method":"pypdf"})
            records.append(rec)
        except Exception as exc:
            records.append({"schema_version":SCHEMA,"document_id":doc_id,"filename":path.name,"relative_path":str(path.relative_to(root)),
              "sha256":doc_hash,"status":"UNREADABLE","error_type":type(exc).__name__,"error":str(exc),"processed_at":datetime.now(timezone.utc).isoformat()})
    manifest={"schema_version":SCHEMA,"generated_at":datetime.now(timezone.utc).isoformat(),"root":str(root.resolve()),
      "document_count":len(records),"status_counts":{s:sum(1 for r in records if r.get("status")==s) for s in ("EXTRACTED","PARTIAL","OCR_REQUIRED","UNREADABLE")},
      "documents":records}
    manifest["manifest_hash"]=_hash(_canonical(manifest))
    _write_atomic(out/"manifest.json",_canonical(manifest)+"\n")
    _write_atomic(out/"chunks.jsonl","".join(_canonical(c)+"\n" for c in chunks))
    queue=[{"document_id":r["document_id"],"filename":r["filename"],"sha256":r["sha256"],"page":p["page"],"reason":"OCR_REQUIRED"}
      for r in records for p in r.get("pages",[]) if p["status"]=="OCR_REQUIRED"]
    _write_atomic(out/"ocr_queue.jsonl","".join(_canonical(q)+"\n" for q in queue))
    return {"manifest_path":str(out/"manifest.json"),"chunks_path":str(out/"chunks.jsonl"),"ocr_queue_path":str(out/"ocr_queue.jsonl"),
      "documents":len(records),"chunks":len(chunks),"ocr_queue_items":len(queue),"status_counts":manifest["status_counts"],"manifest_hash":manifest["manifest_hash"]}
def _write_atomic(path,payload):
    path=Path(path); tmp=path.with_suffix(path.suffix+".tmp");tmp.write_text(payload,encoding="utf-8");tmp.replace(path)
def retrieve_pdf_chunks(index_dir, *, query_terms=(), methodology=None, limit=12):
    """Simple transparent lexical retrieval; no semantic embedding or ranking claims."""
    if limit<1 or limit>200:raise ValueError("limit must be 1..200")
    path=Path(index_dir)/"chunks.jsonl"
    if not path.exists():return {"status":"INDEX_MISSING","chunks":[]}
    terms=[t.casefold() for t in query_terms if t.strip()]
    results=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        c=json.loads(line); text=c["text"].casefold()
        if terms and not all(t in text for t in terms):continue
        if methodology and methodology.casefold() not in text:continue
        results.append(c)
    results.sort(key=lambda c:(c["filename"],c["page_start"],c["chunk_index"]))
    return {"status":"LEXICAL_EXACT_TERM_FILTER","count":len(results[:limit]),"chunks":results[:limit],
      "warning":"Extraction-only text. Verify the original PDF pages; no semantic interpretation."}
