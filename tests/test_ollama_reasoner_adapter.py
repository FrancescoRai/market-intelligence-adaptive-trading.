import json
from unittest.mock import patch
from market_intelligence.ollama_reasoner_adapter import invoke_local_reasoner

def packet():
 return {"request":{"instrument":"EURUSD","as_of":"2026-11-26T10:00:00Z","context":{} }}

def test_reject_non_loopback():
 try: invoke_local_reasoner(packet(),model="test",endpoint="http://example.com/api")
 except ValueError: pass
 else: assert False

def test_provider_json_validates_claim_refs():
 answer={"claims":[{"classification":"OBSERVATION","evidence_ids":["e1"]}],"scenarios":[{"trigger":"break","invalidation":"reclaim"}]}
 payload={"response":json.dumps(answer)}
 with patch("market_intelligence.ollama_reasoner_adapter.urlopen") as u:
  u.return_value.__enter__.return_value.read.return_value=json.dumps(payload).encode()
  out=invoke_local_reasoner(packet(),model="test",evidence_ids={"e1"})
 assert out["status"]=="VALIDATED"

def test_unknown_evidence_rejected():
 answer={"claims":[{"classification":"FORECAST","evidence_ids":["fake"]}],"scenarios":[]}
 payload={"response":json.dumps(answer)}
 with patch("market_intelligence.ollama_reasoner_adapter.urlopen") as u:
  u.return_value.__enter__.return_value.read.return_value=json.dumps(payload).encode()
  out=invoke_local_reasoner(packet(),model="test",evidence_ids=set())
 assert out["status"]=="REJECTED_VALIDATION"
