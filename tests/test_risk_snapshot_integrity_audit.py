import json,hashlib
from market_intelligence.risk_snapshot_integrity_audit import verify_risk_snapshot_file,audit_risk_snapshot_archive
def write_payload(path,payload):
 canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 digest=hashlib.sha256(canonical.encode()).hexdigest()
 path.write_text(json.dumps({"snapshot_hash":digest,**payload},sort_keys=True),encoding="utf-8")
 return digest
def test_snapshot_hash_valid_and_tamper_detected(tmp_path):
 p=tmp_path/"snapshot.json";write_payload(p,{"a":1,"b":"x"})
 assert verify_risk_snapshot_file(p)["status"]=="VALID"
 p.write_text(json.dumps({"snapshot_hash":"0"*64,"a":1}),encoding="utf-8")
 assert verify_risk_snapshot_file(p)["status"]=="INVALID"
def test_archive_audit(tmp_path):
 p=tmp_path/"one.json";write_payload(p,{"payload":"safe"})
 assert audit_risk_snapshot_archive(tmp_path)["status"]=="VALID"
def test_archive_empty(tmp_path):
 assert audit_risk_snapshot_archive(tmp_path)["status"]=="EMPTY"
