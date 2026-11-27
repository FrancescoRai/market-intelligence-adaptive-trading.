from market_intelligence.local_pdf_knowledge_index import build_local_pdf_knowledge_index
import json

def test_page_chunks_index_with_provenance(tmp_path):
 root=tmp_path/"registry";root.mkdir();(root/"doc.json").write_text(json.dumps({"source_id":"D1","title":"Trading book","sha256":"abc","pages":[{"page_number":3,"status":"TEXT_EXTRACTED","text":"Wyckoff accumulation and market structure "*50}]}),encoding="utf-8")
 out=build_local_pdf_knowledge_index(registry_root=root,index_path=tmp_path/"index.json",chunk_chars=400,overlap=30)
 assert out["status"]=="INDEXED" and out["evidence_count"]>1
 payload=json.loads((tmp_path/"index.json").read_text());assert payload["records"][0]["page_start"]==3 and payload["records"][0]["verified"] is False
