"""Strict JSON loader for explicit, operator-authored candidate risk controls.

This loader validates and reconstructs typed controls. It does not select defaults,
approve policies, infer proposals, or authorize execution.
"""
from __future__ import annotations
import json
from decimal import Decimal
from pathlib import Path
from typing import Any

SCHEMA = "miat-explicit-risk-controls/1.0.0"
REQUIRED = {"schema","risk_policy","proposal","portfolio_exposure_policy","approval_metadata"}
def _decimal(value, name):
    if isinstance(value,bool) or value is None: raise ValueError(name+" invalid")
    d=Decimal(str(value))
    if not d.is_finite(): raise ValueError(name+" nonfinite")
    return d
def _strict_keys(obj, required, optional=()):
    if not isinstance(obj,dict): raise ValueError("object expected")
    missing=set(required)-set(obj); extra=set(obj)-set(required)-set(optional)
    if missing or extra: raise ValueError("keys invalid: missing="+",".join(sorted(missing))+" extra="+",".join(sorted(extra)))
def load_explicit_risk_controls(path, *, expected_account_scope=None):
    """Load explicit typed core controls plus a provenance/approval envelope."""
    raw=Path(path).read_text(encoding="utf-8")
    data=json.loads(raw,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON constant")))
    _strict_keys(data,REQUIRED,{"optional_controls"})
    if data["schema"]!=SCHEMA: raise ValueError("schema mismatch")
    p=data["risk_policy"]; q=data["proposal"]; e=data["portfolio_exposure_policy"]; a=data["approval_metadata"]
    _strict_keys(p,("policy_id","version","risk_fraction","account_scope","valid_from","valid_until","approval_reference"))
    _strict_keys(q,("proposal_id","symbol","side","entry_price","stop_price","round_turn_cost_buffer_account_currency_per_lot","cost_buffer_basis","proposed_at"))
    _strict_keys(e,("max_open_positions","max_same_symbol_positions","max_same_symbol_volume"),("require_stop_for_existing_positions","max_total_open_volume"))
    _strict_keys(a,("operator","approval_reference","approved_at","change_reason"))
    for k in ("operator","approval_reference","approved_at","change_reason"):
        if not isinstance(a[k],str) or not a[k].strip(): raise ValueError("approval_metadata."+k+" required")
    if a["approval_reference"]!=p["approval_reference"]: raise ValueError("approval reference mismatch")
    scope=p["account_scope"]
    if not isinstance(scope,str) or not scope.strip(): raise ValueError("account scope required")
    if expected_account_scope is not None and scope!=expected_account_scope: raise ValueError("account scope mismatch")
    for k in ("policy_id","version","valid_from","valid_until","approval_reference"):
        if not isinstance(p[k],str) or not p[k].strip(): raise ValueError("risk_policy."+k+" required")
    for k in ("proposal_id","symbol","side","cost_buffer_basis","proposed_at"):
        if not isinstance(q[k],str) or not q[k].strip(): raise ValueError("proposal."+k+" required")
    if q["side"] not in ("LONG","SHORT"): raise ValueError("proposal side invalid")
    for k in ("valid_from","valid_until"):
        try:
            dt=__import__("datetime").datetime.fromisoformat(p[k].replace("Z","+00:00"))
            if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError()
        except Exception: raise ValueError("risk_policy validity timestamp invalid")
    try:
        dt=__import__("datetime").datetime.fromisoformat(q["proposed_at"].replace("Z","+00:00"))
        if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError()
    except Exception: raise ValueError("proposal timestamp invalid")
    from .risk_engine import RiskPolicy,TradeProposal
    from .risk_portfolio_guard import PortfolioExposurePolicy
    risk_fraction=_decimal(p["risk_fraction"],"risk_fraction")
    if risk_fraction<=0 or risk_fraction>1: raise ValueError("risk_fraction outside (0,1]")
    entry=_decimal(q["entry_price"],"entry_price"); stop=_decimal(q["stop_price"],"stop_price")
    if entry<=0 or stop<=0: raise ValueError("proposal prices must be positive")
    if q["side"]=="LONG" and stop>=entry: raise ValueError("LONG stop must be below entry")
    if q["side"]=="SHORT" and stop<=entry: raise ValueError("SHORT stop must be above entry")
    if _decimal(q["round_turn_cost_buffer_account_currency_per_lot"],"cost buffer")<0: raise ValueError("cost buffer must be nonnegative")
    policy=RiskPolicy(p["policy_id"],p["version"],risk_fraction,scope,p["valid_from"],p["valid_until"],p["approval_reference"])
    proposal=TradeProposal(q["proposal_id"],q["symbol"],q["side"],_decimal(q["entry_price"],"entry_price"),_decimal(q["stop_price"],"stop_price"),_decimal(q["round_turn_cost_buffer_account_currency_per_lot"],"cost buffer"),q["cost_buffer_basis"],q["proposed_at"])
    maxpos=e["max_open_positions"]; maxsym=e["max_same_symbol_positions"]
    if isinstance(maxpos,bool) or not isinstance(maxpos,int) or isinstance(maxsym,bool) or not isinstance(maxsym,int): raise ValueError("position limits must be integers")
    exposure=PortfolioExposurePolicy(maxpos,maxsym,_decimal(e["max_same_symbol_volume"],"max_same_symbol_volume"),e.get("require_stop_for_existing_positions",True),_decimal(e["max_total_open_volume"],"max_total_open_volume") if e.get("max_total_open_volume") is not None else None)
    if not isinstance(e.get("require_stop_for_existing_positions",True),bool): raise ValueError("require_stop boolean invalid")
    if e.get("max_total_open_volume") is not None and _decimal(e["max_total_open_volume"],"max_total_open_volume")<=0: raise ValueError("max_total_open_volume must be positive")
    if _decimal(e["max_same_symbol_volume"],"max_same_symbol_volume")<=0: raise ValueError("max_same_symbol_volume must be positive")
    if maxpos<1 or maxsym<1: raise ValueError("position counts must be positive")
    opt=data.get("optional_controls",{})
    if not isinstance(opt,dict): raise ValueError("optional controls mapping expected")
    # Optional controls remain explicit raw config; only safely recognized metadata is accepted.
    if set(opt)-{"risk_profile","approval_reference","account_state_policy","daily_loss_policy","drawdown_policy","transaction_cost_policy","correlation_policy","aggregate_risk_limit","projected_margin_policy","risk_reference_store_path","circuit_breaker_store_path","audit_path","quote_snapshot","candidate_margin_requirement","margin_calculation_basis","quote_max_age_seconds","pending_order_snapshot","pending_order_max_age_seconds","risk_snapshot_max_age_seconds","risk_snapshot_max_skew_seconds","capture_daily_baseline_if_missing"}: raise ValueError("unknown optional control")
    from hashlib import sha256
    canonical=json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    return {"status":"EXPLICIT_CONTROLS_VALIDATED_REVIEW_ONLY","schema":SCHEMA,"policy":policy,"proposal":proposal,"exposure_policy":exposure,"approval_metadata":a,"optional_controls":opt,"config_hash":sha256(canonical).hexdigest(),"execution_authorized":False,"order_submission_allowed":False,"limitations":["Validation does not independently authenticate approval identity.","Optional controls are reconstructed only by the typed runtime loader.","No orders or execution are permitted."]}
