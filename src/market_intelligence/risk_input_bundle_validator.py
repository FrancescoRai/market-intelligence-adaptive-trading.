"""Structural validation for explicit risk-review input bundles; no risk calculation."""
from __future__ import annotations
from collections.abc import Mapping
REQUIRED=("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")
def validate_candidate_risk_input_bundle(inputs):
 if not isinstance(inputs,Mapping):
  return {"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"],"missing":list(REQUIRED),"execution_authorized":False}
 missing=[k for k in REQUIRED if k not in inputs or inputs[k] is None]
 invalid=[]
 for k in REQUIRED:
  if k in inputs and inputs[k] is not None and not isinstance(inputs[k],Mapping) and not hasattr(inputs[k],"__dataclass_fields__"):
   invalid.append("INPUT_NOT_MAPPING_OR_DATACLASS:"+k)
 reasons=["RISK_INPUT_MISSING:"+k for k in missing]+invalid
 return {"status":"BLOCKED" if reasons else "STRUCTURAL_PASS","reason_codes":sorted(reasons),"missing":missing,"execution_authorized":False}
