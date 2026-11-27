from market_intelligence.methodology_knowledge_catalog import append_catalog_record,catalog_status_summary

def test_record_provenance_and_status(tmp_path):
 r=append_catalog_record(tmp_path,{"document_id":"D","evidence_id":"E","concept_id":"WYCKOFF","claim":"test","page_start":4,"source_sha256":"abc"})
 assert r["status"]=="RECORDED" and catalog_status_summary(tmp_path)["by_status"]["UNCLASSIFIED"]==1
