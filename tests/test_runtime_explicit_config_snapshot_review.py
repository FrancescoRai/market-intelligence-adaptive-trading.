import json
from market_intelligence.explicit_risk_controls_loader import SCHEMA
from market_intelligence.runtime_explicit_config_snapshot_review import review_snapshot_with_explicit_config

def config():
 return {"schema":SCHEMA,"risk_policy":{"policy_id":"p","version":"1","risk_fraction":"0.01","account_scope":"demo","valid_from":"2026-01-01T00:00:00+00:00","valid_until":"2027-01-01T00:00:00+00:00","approval_reference":"A"},"proposal":{"proposal_id":"x","symbol":"EURUSD","side":"LONG","entry_price":"1.1","stop_price":"1.09","round_turn_cost_buffer_account_currency_per_lot":"2","cost_buffer_basis":"explicit","proposed_at":"2026-11-27T10:00:00+00:00"},"portfolio_exposure_policy":{"max_open_positions":3,"max_same_symbol_positions":1,"max_same_symbol_volume":"0.2"},"approval_metadata":{"operator":"operator","approval_reference":"A","approved_at":"2026-11-27T10:00:00+00:00","change_reason":"test"}}

def test_rejects_non_candidate_without_loading():
 r=review_snapshot_with_explicit_config(snapshot_path="missing",controls_path="missing",decision={"classification":"NO_TRADE"})
 assert r["status"]=="BLOCKED" and r["reason_codes"]==["DECISION_NOT_TRADE_CANDIDATE"]

def test_invalid_controls_block_fail_closed(tmp_path):
 f=tmp_path/"cfg.json";f.write_text("{}")
 r=review_snapshot_with_explicit_config(snapshot_path="missing",controls_path=f,decision={"classification":"TRADE_CANDIDATE"})
 assert r["status"]=="BLOCKED" and r["reason_codes"]==["EXPLICIT_RISK_CONFIG_INVALID"]

def test_optional_raw_controls_not_promoted(tmp_path):
 d=config();d["optional_controls"]={"daily_loss_policy":{"threshold":"0.1"}}
 f=tmp_path/"cfg.json";f.write_text(json.dumps(d))
 r=review_snapshot_with_explicit_config(snapshot_path="missing",controls_path=f,decision={"classification":"TRADE_CANDIDATE"})
 assert r["reason_codes"]==["OPTIONAL_CONTROL_RECONSTRUCTION_NOT_IMPLEMENTED"]
