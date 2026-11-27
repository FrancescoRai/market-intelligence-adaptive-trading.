import json
from src.market_intelligence.knowledge_retrieval_engine import retrieve_knowledge
def test_missing_index(tmp_path):
    assert retrieve_knowledge(tmp_path)["status"]=="INDEX_MISSING"
def test_page_grounded_ranking(tmp_path):
    rows=[{"chunk_id":"1","document_sha256":"abc","filename":"a.pdf","page_start":1,"text":"Wyckoff accumulation phase","review_status":"UNREVIEWED"},
          {"chunk_id":"2","document_sha256":"def","filename":"b.pdf","page_start":2,"text":"unrelated content","review_status":"UNREVIEWED"}]
    (tmp_path/"chunks.jsonl").write_text("\n".join(json.dumps(x) for x in rows))
    r=retrieve_knowledge(tmp_path,query="Wyckoff accumulation")
    assert r["count"]==1 and r["results"][0]["citation"]["page_start"]==1
def test_requires_grounded_pages(tmp_path):
    (tmp_path/"chunks.jsonl").write_text(json.dumps({"text":"Wyckoff","filename":"x.pdf"}))
    assert retrieve_knowledge(tmp_path,query="Wyckoff")["count"]==0
