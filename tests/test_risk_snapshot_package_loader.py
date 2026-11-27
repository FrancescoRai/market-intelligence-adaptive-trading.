import hashlib,json
from market_intelligence.risk_snapshot_package_loader import load_verified_risk_snapshot

def envelope(scope="acct",broker="b",server="s"):
 return {"schema_name":"AccountSnapshot","schema_version":1,"snapshot_id":"id","source":"MT5","source_api":"api","broker":broker,"server":server,"account_scope":scope,"observed_at":"2026-01-01T00:00:00+00:00","received_at":"2026-01-01T00:00:00+00:00","source_time":None,"freshness_status":"UNKNOWN","quality_status":"PARTIAL","missing_fields":[],"warnings":[],"normalizer_version":"1"}
def package():
 env=envelope()
 account={"envelope":env,"account_currency":"USD","balance":"1000","equity":"1000","margin_used":"0","margin_free":"1000","margin_level_percent":None,"leverage":100}
 instenv={**env,"schema_name":"InstrumentRiskSnapshot"}
 instrument={"envelope":instenv,"symbol":"EURUSD","currency_base":"EUR","currency_profit":"USD","currency_margin":"USD","point":"0.00001","digits":5,"trade_tick_size":"0.00001","trade_tick_value_raw":"1","trade_tick_value_profit":"1","trade_tick_value_loss":"1","tick_value_currency":"USD","tick_value_unit":"USD_PER_TICK_PER_LOT","contract_size":"100000","volume_min":"0.01","volume_max":"100","volume_step":"0.01","trade_mode":0,"trade_calc_mode":0}
 expenv={**env,"schema_name":"OpenPositionExposureSnapshot"}
 exposure={"envelope":expenv,"query_status":"SUCCESS","coverage":"COMPLETE","positions_count":0,"positions":[]}
 return {"account":account,"instruments":[instrument],"exposure":exposure}
def write(path,data):
 canonical=json.dumps({k:v for k,v in data.items()},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 digest=hashlib.sha256(canonical.encode()).hexdigest()
 path.write_text(json.dumps({"snapshot_hash":digest,**data}),encoding="utf-8")
def test_loader_reconstructs_verified_snapshots_and_keeps_unknown_freshness(tmp_path):
 p=tmp_path/"snap.json";write(p,package())
 r=load_verified_risk_snapshot(p,expected_account_scope="acct",expected_symbol="EURUSD")
 assert r["status"]=="SNAPSHOTS_RECONSTRUCTED_REVIEW_ONLY"
 assert r["account"].equity.__class__.__name__=="Decimal"
 assert r["account"].envelope.freshness_status=="UNKNOWN"
 assert r["execution_authorized"] is False
def test_loader_rejects_scope_mismatch(tmp_path):
 p=tmp_path/"snap.json";write(p,package())
 assert load_verified_risk_snapshot(p,expected_account_scope="wrong")["status"]=="BLOCKED"
def test_loader_rejects_tampered_snapshot(tmp_path):
 p=tmp_path/"snap.json";write(p,package())
 p.write_text(p.read_text().replace('"balance": "1000"','"balance": "900"'))
 assert load_verified_risk_snapshot(p)["status"]=="BLOCKED"
