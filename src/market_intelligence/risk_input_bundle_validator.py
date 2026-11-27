"""Strict typed validation for candidate-risk bundles; structural only, fail-closed."""
from __future__ import annotations
from collections.abc import Mapping
REQUIRED=("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")
def validate_candidate_risk_input_bundle(inputs):
 if not isinstance(inputs,Mapping):
  return {"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"],"missing":list(REQUIRED),"execution_authorized":False}
 missing=[k for k in REQUIRED if k not in inputs or inputs[k] is None]
 if missing:
  return {"status":"BLOCKED","reason_codes":sorted("RISK_INPUT_MISSING:"+k for k in missing),"missing":missing,"execution_authorized":False}
 from .risk_snapshots import AccountSnapshot,InstrumentRiskSnapshot,OpenPositionExposureSnapshot
 from .risk_engine import RiskPolicy,TradeProposal
 from .risk_portfolio_guard import PortfolioExposurePolicy
 expected={"account":AccountSnapshot,"instrument":InstrumentRiskSnapshot,"policy":RiskPolicy,"proposal":TradeProposal,"exposure_snapshot":OpenPositionExposureSnapshot,"exposure_policy":PortfolioExposurePolicy}
 invalid=["RISK_INPUT_TYPE_MISMATCH:"+k for k,t in expected.items() if not isinstance(inputs[k],t)]
 return {"status":"BLOCKED" if invalid else "STRUCTURAL_PASS","reason_codes":sorted(invalid),"missing":[],"execution_authorized":False}
