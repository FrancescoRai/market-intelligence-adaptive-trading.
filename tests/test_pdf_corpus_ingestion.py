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
