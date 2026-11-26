import pytest
from market_intelligence.snapshot_integrity import audit_market_state_snapshot


def snapshot():
    return {"instrument":"XAUUSD","as_of":"2026-11-26T10:00:00Z","evidence_graph":{
        "instrument":"XAUUSD","as_of":"2026-11-26T10:00:00Z","node_count":1,"edge_count":0,
        "nodes":[{"node_id":"n1","instrument":"XAUUSD","available_at":"2026-11-26T09:59:00Z"}],"edges":[]}}

def test_snapshot_integrity_accepts_causal_bounded_graph():
    result=audit_market_state_snapshot(snapshot())
    assert result["valid"] is True
    assert result["status"]=="VALID"
    assert result["execution_authorized"] is False

def test_snapshot_integrity_detects_future_node_and_count_mismatch():
    data=snapshot()
    data["evidence_graph"]["nodes"][0]["available_at"]="2026-11-26T10:01:00Z"
    data["evidence_graph"]["node_count"]=3
    result=audit_market_state_snapshot(data)
    assert result["valid"] is False
    assert "node[0] is after snapshot cutoff" in result["errors"]
    assert "declared node_count does not match actual nodes" in result["errors"]

def test_snapshot_integrity_detects_duplicate_ids_and_dangling_edges():
    data=snapshot()
    data["evidence_graph"]["nodes"].append(dict(data["evidence_graph"]["nodes"][0]))
    data["evidence_graph"]["edges"]=[{"source_node_id":"n1","target_node_id":"missing"}]
    data["evidence_graph"]["node_count"]=2
    data["evidence_graph"]["edge_count"]=1
    result=audit_market_state_snapshot(data)
    assert result["valid"] is False
    assert any("duplicate node_id" in e for e in result["errors"])
    assert any("unknown node" in e for e in result["errors"])

def test_snapshot_integrity_rejects_timezone_naive_cutoff():
    data=snapshot()
    data["as_of"]="2026-11-26T10:00:00"
    with pytest.raises(ValueError,match="timezone-aware"):
        audit_market_state_snapshot(data)

def test_snapshot_integrity_detects_cross_instrument_node():
    data=snapshot()
    data["evidence_graph"]["nodes"][0]["instrument"]="GBPUSD"
    result=audit_market_state_snapshot(data)
    assert result["valid"] is False
    assert result["metrics"]["foreign_instrument_nodes"]==1
    assert any("instrument mismatch" in e for e in result["errors"])

def test_snapshot_integrity_detects_malformed_endpoint_and_self_loop():
    data=snapshot()
    data["evidence_graph"]["edges"]=[
        {"source_node_id":"n1","target_node_id":"n1"},
        {"source_node_id":None,"target_node_id":"n1"},
    ]
    data["evidence_graph"]["edge_count"]=2
    result=audit_market_state_snapshot(data)
    assert result["valid"] is False
    assert any("self-loop" in e for e in result["errors"])
    assert result["metrics"]["malformed_edges"]==1

def test_snapshot_integrity_detects_malformed_relationship_policy():
    data=snapshot()
    data["evidence_graph"]["relationship_policy"]="invalid"
    result=audit_market_state_snapshot(data)
    assert result["valid"] is False
    assert "relationship_policy must be a mapping" in result["errors"]
