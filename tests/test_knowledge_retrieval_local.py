from market_intelligence.knowledge_retrieval_local import retrieve_local_knowledge
import json


def test_local_retrieval_exact_overlap(tmp_path):
    (tmp_path/"doc.json").write_text(json.dumps({
        "evidence":[{
            "document_id":"D1",
            "evidence_id":"D1-P2",
            "available_at":"2026-11-27T09:00:00Z",
            "text":"Wyckoff accumulation distribution market structure",
            "page_start":2,
        }]
    }),encoding="utf-8")
    result=retrieve_local_knowledge("Wyckoff accumulation",root=tmp_path,as_of="2026-11-27T12:00:00Z")
    assert result["status"]=="FOUND"
    assert result["items"][0]["document_id"]=="D1"
    assert result["items"][0]["evidence_id"]=="D1-P2"
    assert result["method"]=="DETERMINISTIC_LEXICAL_NOT_SEMANTIC"


def test_retrieval_excludes_future_and_missing_availability(tmp_path):
    (tmp_path/"doc.json").write_text(json.dumps({"evidence":[
        {"document_id":"D1","evidence_id":"past","available_at":"2026-11-27T10:00:00Z","page_start":1,"text":"Wyckoff accumulation"},
        {"document_id":"D2","evidence_id":"future","available_at":"2026-11-27T13:00:00Z","page_start":1,"text":"Wyckoff accumulation"},
        {"document_id":"D3","evidence_id":"missing","processed_at":"2026-11-27T09:00:00Z","page_start":1,"text":"Wyckoff accumulation"},
    ]}),encoding="utf-8")
    result=retrieve_local_knowledge("Wyckoff accumulation",root=tmp_path,as_of="2026-11-27T12:00:00Z")
    assert [item["evidence_id"] for item in result["items"]]==["past"]
    assert result["excluded"]["future_available_at"]==1
    assert result["excluded"]["missing_available_at"]==1


def test_retrieval_requires_document_provenance(tmp_path):
    (tmp_path/"doc.json").write_text(json.dumps({"evidence":[
        {"evidence_id":"orphan","available_at":"2026-11-27T10:00:00Z","text":"Wyckoff accumulation"}
    ]}),encoding="utf-8")
    result=retrieve_local_knowledge("Wyckoff accumulation",root=tmp_path,as_of="2026-11-27T12:00:00Z")
    assert result["status"]=="NO_MATCH"
    assert result["excluded"]["missing_document_provenance"]==1
