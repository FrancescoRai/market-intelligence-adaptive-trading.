from decimal import Decimal
import json
import pytest
from market_intelligence.explicit_risk_controls_loader import load_explicit_risk_controls,SCHEMA

def sample():
 return {"schema":SCHEMA,"risk_policy":{"policy_id":"p1","version":"1","risk_fraction":"0.01","account_scope":"demo","valid_from":"2026-01-01T00:00:00+00:00","valid_until":"2027-01-01T00:00:00+00:00","approval_reference":"APP-1"},"proposal":{"proposal_id":"x1","symbol":"EURUSD","side":"LONG","entry_price":"1.1","stop_price":"1.09","round_turn_cost_buffer_account_currency_per_lot":"2","cost_buffer_basis":"operator estimate","proposed_at":"2026-11-27T10:00:00+00:00"},"portfolio_exposure_policy":{"max_open_positions":3,"max_same_symbol_positions":1,"max_same_symbol_volume":"0.2","require_stop_for_existing_positions":True},"approval_metadata":{"operator":"operator","approval_reference":"APP-1","approved_at":"2026-11-26T10:00:00+00:00","change_reason":"explicit review"},"optional_controls":{}}

def test_load_typed_controls_and_hash(tmp_path):
 f=tmp_path/"risk.json";f.write_text(json.dumps(sample()))
 r=load_explicit_risk_controls(f,expected_account_scope="demo")
 assert r["status"]=="EXPLICIT_CONTROLS_VALIDATED_REVIEW_ONLY"
 assert r["policy"].risk_fraction==Decimal("0.01")
 assert r["proposal"].symbol=="EURUSD"
 assert r["execution_authorized"] is False

def test_scope_mismatch(tmp_path):
 f=tmp_path/"risk.json";f.write_text(json.dumps(sample()))
 with pytest.raises(ValueError):load_explicit_risk_controls(f,expected_account_scope="other")

def test_unknown_fields_fail_closed(tmp_path):
 d=sample();d["risk_policy"]["AI_auto_approval"]=True
 f=tmp_path/"risk.json";f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)

def test_approval_reference_mismatch(tmp_path):
 d=sample();d["approval_metadata"]["approval_reference"]="different"
 f=tmp_path/"risk.json";f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)


def test_reject_invalid_side_and_limits(tmp_path):
 d=sample();d['proposal']['side']='BUY';f=tmp_path/'risk.json';f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)
 d=sample();d['portfolio_exposure_policy']['max_open_positions']=0;f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)


def test_reject_risk_fraction_out_of_range(tmp_path):
 d=sample();d["risk_policy"]["risk_fraction"]="1.01";f=tmp_path/"cfg.json";f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)

def test_reject_long_stop_above_entry(tmp_path):
 d=sample();d["proposal"]["stop_price"]="1.11";f=tmp_path/"cfg.json";f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)

def test_reject_short_stop_below_entry(tmp_path):
 d=sample();d["proposal"]["side"]="SHORT";d["proposal"]["stop_price"]="1.09";f=tmp_path/"cfg.json";f.write_text(json.dumps(d))
 with pytest.raises(ValueError):load_explicit_risk_controls(f)
