from market_intelligence.integration_gate_a320 import evaluate_integration_gate
def test_gate_blocks_missing_components_and_never_authorizes():
 p=evaluate_integration_gate(unified_decision={},risk_adapter={},shadow_cycle={},linkage_audit={},recovery_review={})
 assert p["status"]=="BLOCKED" and p["execution_authorized"] is False
