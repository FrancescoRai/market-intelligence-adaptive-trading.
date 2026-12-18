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
 with patch("market_intelligence.ollama_reasoner_adapter.build_opener") as u:
  u.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps(payload).encode()
  out=invoke_local_reasoner(packet(),model="test",evidence_ids={"e1"})
 assert out["status"]=="VALIDATED"

def test_unknown_evidence_rejected():
 answer={"claims":[{"classification":"FORECAST","evidence_ids":["fake"]}],"scenarios":[]}
 payload={"response":json.dumps(answer)}
 with patch("market_intelligence.ollama_reasoner_adapter.build_opener") as u:
  u.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps(payload).encode()
  out=invoke_local_reasoner(packet(),model="test",evidence_ids=set())
 assert out["status"]=="REJECTED_VALIDATION"


def test_rejects_non_loopback_and_redirect_capable_endpoint_shapes():
 for endpoint in ("https://127.0.0.1:11434/api/generate","http://example.com/api/generate","http://localhost:11434/api/generate","http://127.0.0.1:11434/redirect","http://user:pass@127.0.0.1:11434/api/generate"):
  try:
   invoke_local_reasoner(packet(),model="qwen",endpoint=endpoint)
  except ValueError:
   pass
  else:
   raise AssertionError("unsafe endpoint must be rejected")


def test_rejects_nonfinite_timeout_and_request_payload():
 for timeout in (float("nan"),float("inf"),0,-1):
  try: invoke_local_reasoner(packet(),model="qwen",timeout_seconds=timeout)
  except ValueError: pass
  else: raise AssertionError("invalid timeout must be rejected")
 bad=packet();bad["request"]["unsafe"]=float("nan")
 try: invoke_local_reasoner(bad,model="qwen")
 except ValueError: pass
 else: raise AssertionError("nonfinite request payload must be rejected")


def test_provider_response_rejects_duplicate_keys_and_nan():
 for raw in ('{"response":"{}","response":"{}"}','{"response":"NaN"}'):
  with patch("market_intelligence.ollama_reasoner_adapter.build_opener") as opener:
   opener.return_value.open.return_value.__enter__.return_value.read.return_value=raw.encode()
   result=invoke_local_reasoner(packet(),model="qwen")
   assert result["status"] in {"INVALID_PROVIDER_ENVELOPE","INVALID_REASONER_JSON"}


def test_local_reasoner_disables_environment_proxy_handler():
 from market_intelligence.ollama_reasoner_adapter import ProxyHandler
 with patch("market_intelligence.ollama_reasoner_adapter.build_opener") as opener:
  opener.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps({"response":json.dumps({"claims":[],"scenarios":[]})}).encode()
  invoke_local_reasoner(packet(),model="qwen")
  args=opener.call_args.args
  assert any(isinstance(handler,ProxyHandler) for handler in args)


def test_local_reasoner_bounds_ollama_context_and_generation():
 with patch("market_intelligence.ollama_reasoner_adapter.build_opener") as opener:
  opener.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps({"response":json.dumps({"claims":[],"scenarios":[]})}).encode()
  invoke_local_reasoner(packet(),model="qwen")
  request=opener.return_value.open.call_args.args[0]
  payload=json.loads(request.data)
  assert payload["options"]["num_ctx"]==4096
  assert payload["options"]["num_predict"]==512
