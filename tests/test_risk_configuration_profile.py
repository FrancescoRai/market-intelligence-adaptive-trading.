from src.market_intelligence.risk_configuration_profile import RiskConfigurationProfile,validate_risk_profile

def test_profile_blocks_required_control_missing():
 p=RiskConfigurationProfile("base","1",("daily_loss",),("drawdown",),0,"APP-1","acct")
 r=validate_risk_profile(p,{"daily_loss":False,"drawdown":False},account_scope="acct",approval_reference="APP-1")
 assert r.status=="BLOCKED"
 assert "daily_loss" in r.missing_required_controls

def test_profile_passes_complete():
 p=RiskConfigurationProfile("base","1",("daily_loss",),(),0,"APP-1","acct")
 r=validate_risk_profile(p,{"daily_loss":True},account_scope="acct",approval_reference="APP-1")
 assert r.status=="PASS_PROFILE_REVIEW"
