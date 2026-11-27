from market_intelligence.local_model_adapter import invoke_local_model

def test_blocks_missing_model():
 r=invoke_local_model({},model="")
 assert r["status"]=="BLOCKED" and r["execution_authorized"] is False
