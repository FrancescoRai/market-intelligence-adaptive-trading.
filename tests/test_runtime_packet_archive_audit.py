import json,hashlib
from pathlib import Path
from src.market_intelligence.runtime_packet_archive_audit import verify_runtime_packet_file,verify_runtime_packet_archive
def write_packet(root):
 packet={"schema_version":"runtime-shadow-cycle/0.2.0","instrument":"TEST","as_of":"2026-01-01T00:00:00+00:00","execution_authorized":False,"order_submission_allowed":False}
 h=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 packet["packet_hash"]=h;p=root/(h+".json");p.write_text(json.dumps(packet),encoding="utf-8");return p
def test_packet_valid(tmp_path):
 p=write_packet(tmp_path);assert verify_runtime_packet_file(p)["status"]=="PASS"
def test_tamper_detected(tmp_path):
 p=write_packet(tmp_path);d=json.loads(p.read_text());d["instrument"]="TAMPER";p.write_text(json.dumps(d));assert "PACKET_HASH_MISMATCH" in verify_runtime_packet_file(p)["issues"]
def test_archive(tmp_path):
 write_packet(tmp_path);assert verify_runtime_packet_archive(tmp_path)["status"]=="PASS"
def test_archive_empty(tmp_path):
 assert verify_runtime_packet_archive(tmp_path)["status"]=="EMPTY"

def test_packet_missing_identity_fields_rejected(tmp_path):
 packet={"packet_hash":"a"*64,"execution_authorized":False,"order_submission_allowed":False}
 p=tmp_path/(packet["packet_hash"]+".json");p.write_text(json.dumps(packet))
 r=verify_runtime_packet_file(p)
 assert "SCHEMA_VERSION_MISSING" in r["issues"]
 assert "INSTRUMENT_MISSING" in r["issues"]
 assert "AS_OF_MISSING" in r["issues"]

def test_as_of_naive_timestamp_rejected(tmp_path):
 packet={"schema_version":"runtime-shadow-cycle/0.2.0","instrument":"TEST","as_of":"2026-01-01T00:00:00","execution_authorized":False,"order_submission_allowed":False}
 h=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 packet["packet_hash"]=h;p=tmp_path/(h+".json");p.write_text(json.dumps(packet))
 assert "AS_OF_NOT_TIMEZONE_AWARE" in verify_runtime_packet_file(p)["issues"]
