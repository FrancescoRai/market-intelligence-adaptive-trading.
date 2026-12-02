from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.candidate_risk_pipeline import assess_candidate_risk
from market_intelligence.risk_engine import RiskPolicy,TradeProposal
from market_intelligence.risk_portfolio_guard import PortfolioExposurePolicy
from market_intelligence.risk_snapshots import build_account_snapshot,build_instrument_risk_snapshot,build_open_position_snapshot

COMMON={"source":"test","broker":"b","server":"s","account_scope":"acct","observed_at":"2026-11-24T07:00:00Z","received_at":"2026-11-24T07:00:01Z","freshness_status":"FRESH"}
def test_pipeline_blocks_incomplete_exposure_and_never_authorizes():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")))
    assert result["classification"]=="BLOCKED"
    assert result["execution_authorized"] is False

def test_pipeline_can_persist_review_audit(tmp_path):
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    ledger=tmp_path/"risk.json"
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),audit_path=str(ledger),recorded_at="2026-11-24T07:00:03Z")
    assert result["audit_record"]["status"]=="RECORDED"
    assert result["execution_authorized"] is False

from market_intelligence.daily_loss_risk_guard import DailyLossPolicy
from market_intelligence.drawdown_risk_guard import DrawdownPolicy

def test_pipeline_configured_daily_loss_without_baseline_blocks():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),daily_loss_policy=DailyLossPolicy(Decimal(".05")))
    assert result["daily_loss_review"]["reason_codes"]==("DAILY_BASELINE_REQUIRED",)
    assert result["daily_loss_policy"]=={"max_loss_fraction":"0.05","max_loss_amount":None}
    assert result["classification"]=="BLOCKED" and result["execution_authorized"] is False

def test_pipeline_configured_drawdown_without_high_water_blocks():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),drawdown_policy=DrawdownPolicy(Decimal(".10")))
    assert result["drawdown_review"]["reason_codes"]==("HIGH_WATER_SNAPSHOT_REQUIRED",)
    assert result["classification"]=="BLOCKED" and result["execution_authorized"] is False

def test_pipeline_corrupt_reference_ledger_fail_closes(tmp_path):
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    corrupt=tmp_path/"risk.jsonl"; corrupt.write_text('{"broken":true}\n',encoding="utf-8")
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),daily_loss_policy=DailyLossPolicy(Decimal(".05")),risk_reference_store_path=str(corrupt))
    assert result["classification"]=="BLOCKED"
    assert result["risk_reference_store_errors"]
    assert result["execution_authorized"] is False

from src.market_intelligence.risk_configuration_profile import RiskConfigurationProfile

def test_pipeline_integrates_profile_and_blocks_missing_required_controls():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    profile=RiskConfigurationProfile("p","1",("daily_loss",),(),0,"APP","acct")
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),risk_profile=profile,risk_profile_approval_reference="APP",risk_profile_account_scope="acct")
    assert result["risk_configuration_profile_review"]["status"]=="BLOCKED"
    assert result["classification"]=="BLOCKED" and result["execution_authorized"] is False

def test_pipeline_integrates_valid_fx_conversion_review():
    from src.market_intelligence.currency_exposure_contract import FxConversionSnapshot
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    fx=(FxConversionSnapshot("EUR","USD",Decimal("1.1"),"2026-11-24T07:00:00Z","test","fx1"),)
    profile=RiskConfigurationProfile("fx-profile","1",("currency_exposure",),(),0,"FX-APP","acct")
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),currency_exposure_native={"EUR":Decimal("10")},fx_conversion_snapshots=fx,currency_exposure_account_currency="USD",currency_exposure_decision_at="2026-11-24T07:00:02Z",risk_profile=profile,risk_profile_approval_reference="FX-APP",risk_profile_account_scope="acct")
    assert result["currency_exposure_review"]["status"]=="PASS_FOR_RISK_REVIEW"
    assert result["risk_configuration_profile_review"]["status"]=="PASS_PROFILE_REVIEW"
    assert result["currency_exposure_review"]["used_fx_snapshot_ids"]==("fx1",)
    assert result["execution_authorized"] is False

def test_pipeline_integrates_broker_metadata_and_blocks_invalid():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    metadata={"broker":"B","server":"S","symbol":"XAUUSD","tick_size":"0.1","contract_size":"100","volume_min":"0.1","volume_max":"100","volume_step":"0.1","margin_model":"broker","trading_mode":"enabled","metadata_snapshot_id":"m1","observed_at":"2026-11-24T07:00:00Z","decision_at":"2026-11-24T07:00:02Z"}
    profile=RiskConfigurationProfile("broker-profile","1",("broker_metadata",),(),0,"BROKER-APP","acct")
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),broker_metadata_input=metadata,risk_profile=profile,risk_profile_approval_reference="BROKER-APP",risk_profile_account_scope="acct")
    assert result["broker_metadata_review"]["status"]=="PASS_FOR_RISK_REVIEW"
    assert result["risk_configuration_profile_review"]["status"]=="PASS_PROFILE_REVIEW"
    assert result["risk_review_summary"]["component_statuses"]["broker_metadata"]=="PASS_FOR_RISK_REVIEW"
    assert result["execution_authorized"] is False


def test_pipeline_blocks_incomplete_fx_pair():
    account=build_account_snapshot(SimpleNamespace(currency="USD",balance=10000,equity=10000,margin=0,margin_free=10000,margin_level=None,leverage=100),**COMMON)
    info=SimpleNamespace(point="0.01",digits=2,trade_tick_size="0.1",trade_tick_value="1",trade_tick_value_profit="1",trade_tick_value_loss="1",trade_contract_size="100",volume_min="0.1",volume_max="100",volume_step="0.1",trade_mode=4,trade_calc_mode=1,currency_base="XAU",currency_profit="USD",currency_margin="USD")
    instrument=build_instrument_risk_snapshot(info,symbol="XAUUSD",**COMMON,tick_value_currency="USD",tick_value_unit="USD_PER_TICK_PER_LOT")
    policy=RiskPolicy("p","1",Decimal("0.01"),"acct","2026-11-24T06:00:00Z","2026-11-24T08:00:00Z","operator-ref")
    proposal=TradeProposal("p1","XAUUSD","LONG",Decimal("2000"),Decimal("1990"),Decimal("0"),"explicit","2026-11-24T07:00:02Z")
    exposure=build_open_position_snapshot(None,buy_type=0,sell_type=1,**COMMON)
    result=assess_candidate_risk(account,instrument,policy,proposal,exposure,PortfolioExposurePolicy(3,2,Decimal("2")),currency_exposure_native={"EUR":Decimal("10")})
    assert result["currency_exposure_review"]["status"]=="BLOCKED"
    assert result["classification"]=="BLOCKED"
    assert result["execution_authorized"] is False
