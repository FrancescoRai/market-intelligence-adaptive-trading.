import json
from unittest.mock import patch

from market_intelligence.local_model_adapter import invoke_local_model, ProxyHandler

def test_blocks_missing_model():
 r=invoke_local_model({},model="")
 assert r["status"]=="BLOCKED" and r["execution_authorized"] is False

def test_blocks_non_loopback_endpoint_without_network_call():
 r=invoke_local_model({},model="local-model",endpoint="https://example.com/api/generate")
 assert r["status"]=="BLOCKED"
 assert r["reason"]=="LOCAL_LOOPBACK_ENDPOINT_REQUIRED"
 assert r["execution_authorized"] is False


def _valid_analysis():
 return {"observed_facts":[],"source_evidence":[],"primary_hypothesis":"insufficient evidence",
  "alternative_hypotheses":[],"scenarios":[],"invalidation_conditions":[],"uncertainties":[],
  "missing_data":["market observations"],"no_trade_conditions":["do not trade without evidence"],"what_would_change_view":[]}


def test_local_model_uses_proxy_free_transport_and_validates_json_response():
 envelope={"response":json.dumps(_valid_analysis())}
 with patch("market_intelligence.local_model_adapter.build_opener") as opener:
  opener.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps(envelope).encode()
  result=invoke_local_model({},model="qwen")
 assert result["status"]=="RESPONSE_RECEIVED"
 assert result["execution_authorized"] is False
 assert any(isinstance(handler,ProxyHandler) for handler in opener.call_args.args)


def test_local_model_rejects_endpoint_variants_and_bad_timeout():
 for endpoint in ("http://localhost:11434/api/generate", "http://127.0.0.1/redirect",
                  "http://user:pass@127.0.0.1:11434/api/generate",
                  "http://127.0.0.1:11434/api/generate?x=1"):
  assert invoke_local_model({},model="qwen",endpoint=endpoint)["status"]=="BLOCKED"
 for timeout in (0,-1,float("nan"),float("inf"),True):
  assert invoke_local_model({},model="qwen",timeout_seconds=timeout)["reason"]=="INVALID_TIMEOUT"


def test_local_model_rejects_duplicate_or_nonstandard_json():
 for raw in ('{"response":"{}","response":"{}"}', '{"response":NaN}'):
  with patch("market_intelligence.local_model_adapter.build_opener") as opener:
   opener.return_value.open.return_value.__enter__.return_value.read.return_value=raw.encode()
   assert invoke_local_model({},model="qwen")["status"]=="BLOCKED"


def test_local_model_rejects_oversized_provider_response():
 with patch("market_intelligence.local_model_adapter.build_opener") as opener:
  opener.return_value.open.return_value.__enter__.return_value.read.return_value=b"x"*9_000_000
  assert invoke_local_model({},model="qwen")["reason"]=="PROVIDER_RESPONSE_TOO_LARGE"
