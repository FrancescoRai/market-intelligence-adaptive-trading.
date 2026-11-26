"""A-320: fail-closed integration readiness gate for shadow-cycle contracts."""
def evaluate_integration_gate(*,unified_decision,risk_adapter,shadow_cycle,linkage_audit,recovery_review):
 components={"unified_decision":unified_decision,"risk_adapter":risk_adapter,"shadow_cycle":shadow_cycle,"linkage_audit":linkage_audit,"recovery_review":recovery_review}
 missing=[name for name,value in components.items() if not isinstance(value,dict)]
 blockers=[]
 if missing:blockers.extend("COMPONENT_MISSING:"+n for n in missing)
 for name,p in components.items():
  if not isinstance(p,dict):continue
  if p.get("execution_authorized") is not False: blockers.append("EXECUTION_FLAG_UNSAFE:"+name)
  if name=="unified_decision" and p.get("status") not in {"DECISION_REVIEW_READY","BLOCKED"}:blockers.append("UNIFIED_STATUS_INVALID")
  if name=="risk_adapter" and p.get("status") not in {"PASS_FOR_SHADOW_REVIEW","BLOCKED"}:blockers.append("RISK_ADAPTER_STATUS_INVALID")
  if name=="shadow_cycle" and p.get("execution_authorized") is not False: blockers.append("CYCLE_FLAG_INVALID")
  if name=="linkage_audit" and p.get("status") not in {"PASS","PARTIAL","BLOCKED"}:blockers.append("LINKAGE_STATUS_INVALID")
  if name=="recovery_review" and p.get("resume_authorized") is not False: blockers.append("RECOVERY_AUTHORIZATION_UNSAFE")
 return {"schema_version":"integration-gate/0.1.0","components_present":len(components)-len(missing),"components_required":len(components),"missing_components":missing,"blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers else "CONTRACT_SHAPE_PASS_NOT_RUNTIME_VALIDATION","execution_authorized":False,"live_trading_enabled":False,"limitations":["Contract-shape gate only; does not represent pytest, runtime, causal data, broker, or execution verification."]}
