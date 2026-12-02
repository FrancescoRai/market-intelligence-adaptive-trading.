from pathlib import Path
import json
from src.market_intelligence.pdf_corpus_ingestion import _chunk_text, retrieve_pdf_chunks

def test_chunk_bounds_and_empty():
    assert _chunk_text("")==[]
    assert _chunk_text("a"*300,max_chars=200,overlap=20)

def test_retrieval_missing_index(tmp_path):
    assert retrieve_pdf_chunks(tmp_path)["status"]=="INDEX_MISSING"

def test_lexical_retrieval(tmp_path):
    (tmp_path/"chunks.jsonl").write_text(json.dumps({"filename":"x.pdf","page_start":2,"chunk_index":0,"text":"Wyckoff accumulation"} )+"\n")
    result=retrieve_pdf_chunks(tmp_path,query_terms=["Wyckoff"])
    assert result["count"]==1 and result["chunks"][0]["page_start"]==2

def test_ingestion_cli_creates_auditable_manifest_and_ocr_queue(tmp_path,monkeypatch,capsys):
    import sys
    from types import SimpleNamespace
    from src.market_intelligence.pdf_corpus_ingestion_cli import main
    source=tmp_path/"source";source.mkdir();(source/"fixture.pdf").write_bytes(b"synthetic-pdf")
    class Page:
        def __init__(self,text):self.text=text
        def extract_text(self):return self.text
    class Reader:
        def __init__(self,path):self.pages=[Page("Wyckoff source text"),Page("")]
    monkeypatch.setitem(sys.modules,"pypdf",SimpleNamespace(PdfReader=Reader))
    output=tmp_path/"corpus"
    assert main(["--directory",str(source),"--output",str(output)])==1
    result=json.loads(capsys.readouterr().out)
    assert result["status"]=="INGESTED_WITH_GAPS" and result["documents"]==1
    manifest=json.loads((output/"manifest.json").read_text())
    assert manifest["documents"][0]["ocr_required_pages"]==1
    assert len((output/"ocr_queue.jsonl").read_text().splitlines())==1
    from src.market_intelligence.pdf_corpus_coverage_audit import audit_pdf_manifest
    audit=audit_pdf_manifest(output/"manifest.json",expected_documents=1)
    assert audit["status"]=="INCOMPLETE" and "OCR_QUEUE_NONEMPTY" in audit["issues"]

def test_ingestion_chunks_are_searchable_with_page_and_hash_citations(tmp_path,monkeypatch,capsys):
    import sys
    from types import SimpleNamespace
    from src.market_intelligence.pdf_corpus_ingestion_cli import main as ingest
    from src.market_intelligence.pdf_corpus_search_cli import main as search
    source=tmp_path/"source";source.mkdir();(source/"fixture.pdf").write_bytes(b"synthetic-pdf")
    class Page:
        def extract_text(self):return "Wyckoff accumulation evidence"
    class Reader:
        def __init__(self,path):self.pages=[Page()]
    monkeypatch.setitem(sys.modules,"pypdf",SimpleNamespace(PdfReader=Reader))
    output=tmp_path/"corpus"
    assert ingest(["--directory",str(source),"--output",str(output)])==0
    capsys.readouterr()
    assert search(["Wyckoff", "--index",str(output)])==0
    result=json.loads(capsys.readouterr().out)
    assert result["count"]==1
    citation=result["results"][0]["citation"]
    assert citation["page_start"]==1 and len(citation["document_sha256"])==64
    assert result["results"][0]["review_status"]=="UNREVIEWED"
