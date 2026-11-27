from market_intelligence.runtime_integration_audit import audit_runtime_wiring
def test_runtime_static_inventory_lists_core_modules():
 p=audit_runtime_wiring()
 assert p["components"] and p["execution_authorized"] is False
