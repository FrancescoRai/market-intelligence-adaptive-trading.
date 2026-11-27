import json,hashlib
from src.market_intelligence.pdf_corpus_coverage_audit import audit_pdf_manifest

def manifest(docs):
 return {"documents":docs,"manifest_hash":"x"}
def doc(hash="a"*64,status="EXTRACTED"):
 return {"sha256":hash,"page_count":3,"extracted_pages":3,"ocr_required_pages":0,"status":status}

def test_exact_coverage_report(tmp_path):
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([doc(hashlib.sha256(str(i).encode()).hexdigest()) for i in range(86])) ))
 r=audit_pdf_manifest(p)
 assert r["actual_documents"]==86 and r["status"]=="COVERAGE_REPORTED"

def test_missing_count_and_ocr_flag(tmp_path):
 d=doc();d["ocr_required_pages"]=1;d["extracted_pages"]=2
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([d])))
 r=audit_pdf_manifest(p)
 assert r["status"]=="INCOMPLETE"
 assert "DOCUMENT_COUNT_MISMATCH" in r["issues"] and "OCR_QUEUE_NONEMPTY" in r["issues"]

def test_duplicate_hash_detected(tmp_path):
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([doc(),doc()])))
 assert "DUPLICATE_HASHES" in audit_pdf_manifest(p)["issues"]

def test_missing_manifest_blocked(tmp_path):
 assert audit_pdf_manifest(tmp_path/"none.json")["status"]=="BLOCKED"
