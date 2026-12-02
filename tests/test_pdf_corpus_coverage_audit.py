import json,hashlib
from src.market_intelligence.pdf_corpus_coverage_audit import audit_pdf_manifest

def manifest(docs):
 value={"schema_version":"pdf-corpus-ingestion/0.1.0","generated_at":"2026-12-02T10:00:00+00:00","root":"fixture",
  "document_count":len(docs),"status_counts":{s:sum(d.get("status")==s for d in docs) for s in ("EXTRACTED","PARTIAL","OCR_REQUIRED","UNREADABLE")},"documents":docs}
 value["manifest_hash"]=hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 return value
def doc(hash="a"*64,status="EXTRACTED"):
 return {"sha256":hash,"page_count":3,"extracted_pages":3,"ocr_required_pages":0,"status":status}

def test_exact_coverage_report(tmp_path):
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([doc(hashlib.sha256(str(i).encode()).hexdigest()) for i in range(86)])))
 r=audit_pdf_manifest(p)
 assert r["actual_documents"]==86 and r["status"]=="COVERAGE_REPORTED"

def test_manifest_hash_is_verified_before_coverage_is_reported(tmp_path):
 data=manifest([doc()]);data["documents"][0]["page_count"]=300
 p=tmp_path/"manifest.json";p.write_text(json.dumps(data))
 r=audit_pdf_manifest(p)
 assert r["status"]=="BLOCKED" and r["reason"]=="MANIFEST_HASH_INVALID"

def test_missing_count_and_ocr_flag(tmp_path):
 d=doc();d["ocr_required_pages"]=1;d["extracted_pages"]=2
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([d])))
 r=audit_pdf_manifest(p)
 assert r["status"]=="INCOMPLETE"
 assert "DOCUMENT_COUNT_MISMATCH" in r["issues"] and "OCR_QUEUE_NONEMPTY" in r["issues"]

def test_resealed_manifest_with_inconsistent_page_rows_is_incomplete(tmp_path):
 d=doc();d["pages"]=[{"page":1,"status":"EXTRACTED"}]
 data=manifest([d]);p=tmp_path/"manifest.json";p.write_text(json.dumps(data))
 assert "DOCUMENT_COVERAGE_INCONSISTENT" in audit_pdf_manifest(p)["issues"]

def test_duplicate_hash_detected(tmp_path):
 p=tmp_path/"manifest.json";p.write_text(json.dumps(manifest([doc(),doc()])))
 assert "DUPLICATE_HASHES" in audit_pdf_manifest(p)["issues"]

def test_missing_manifest_blocked(tmp_path):
 assert audit_pdf_manifest(tmp_path/"none.json")["status"]=="BLOCKED"

def test_cli_runs_manifest_audit_and_writes_report(tmp_path,capsys):
 from src.market_intelligence.cli import build_parser
 data=manifest([doc(hashlib.sha256(b"one").hexdigest())])
 source=tmp_path/"manifest.json";source.write_text(json.dumps(data))
 output=tmp_path/"audit.json"
 args=build_parser().parse_args(["pdf-corpus-audit","--manifest",str(source),"--expected-documents","1","--output",str(output)])
 assert args.func(args)==0
 printed=json.loads(capsys.readouterr().out)
 assert printed["status"]=="COVERAGE_REPORTED"
 assert json.loads(output.read_text())["status"]=="COVERAGE_REPORTED"
