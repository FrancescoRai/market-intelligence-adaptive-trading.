"""A-321 static runtime wiring inventory for MIATS."""
from __future__ import annotations
from pathlib import Path
def audit_runtime_wiring(root=None):
 base=Path(root) if root else Path(__file__).resolve().parents[2]
 modules={"context":"integrated_market_context_pipeline.py","scenario_candidates":"conditional_scenario_candidates.py","thesis":"market_thesis_synthesis.py","review":"context_review_bridge.py","offline_cycle":"offline_intelligence_cycle.py","risk_bridge":"decision_risk_bridge.py","session":"shadow_session_engine.py","risk_snapshots":"risk_snapshots.py"}
 checks=[]
 for name,filename in modules.items():
  path=base/"src"/"market_intelligence"/filename
  checks.append({"component":name,"path":str(path),"exists":path.is_file(),"status":"PRESENT" if path.is_file() else "MISSING"})
 missing=[x["component"] for x in checks if not x["exists"]]
 return {"schema_version":"runtime-wiring-audit/0.1.0","components":checks,"missing":missing,"status":"BLOCKED" if missing else "STATIC_INVENTORY_COMPLETE_NOT_RUNTIME_VERIFIED","execution_authorized":False,"limitations":["Static file existence only; not imports, invocation, runtime integration, or test verification."]}
