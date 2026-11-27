from market_intelligence.knowledge_retrieval_local import retrieve_local_knowledge
import json

def test_local_retrieval_exact_overlap(tmp_path):
 (tmp_path/"doc.json").write_text(json.dumps({"evidence":[{"document_id":"D1","text":"Wyckoff accumulation distribution market structure","page_start":2}]}),encoding="utf-8")
 r=retrieve_local_knowledge("Wyckoff accumulation",root=tmp_path)
 assert r["status"]=="FOUND" and r["items"][0]["document_id"]=="D1"
 assert r["method"]=="DETERMINISTIC_LEXICAL_NOT_SEMANTIC"
