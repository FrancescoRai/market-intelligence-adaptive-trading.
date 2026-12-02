from market_intelligence.local_model_adapter import invoke_local_model

def test_blocks_missing_model():
 r=invoke_local_model({},model="")
 assert r["status"]=="BLOCKED" and r["execution_authorized"] is False

def test_blocks_non_loopback_endpoint_without_network_call():
 r=invoke_local_model({},model="local-model",endpoint="https://example.com/api/generate")
 assert r["status"]=="BLOCKED"
 assert r["reason"]=="LOCAL_LOOPBACK_ENDPOINT_REQUIRED"
 assert r["execution_authorized"] is False
