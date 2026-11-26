from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.daily_loss_risk_guard import DailyLossPolicy,assess_daily_loss
from market_intelligence.risk_snapshots import build_account_snapshot

COMMON={"source":"test","broker":"b","server":"s","account_scope":"acct","received_at":"2026-11-26T12:00:01Z","freshness_status":"FRESH"}
def snap(equity, stamp):
 return build_account_snapshot(SimpleNamespace(currency="USD",balance=equity,equity=equity,margin=0,margin_free=equity,margin_level=None,leverage=100),**COMMON,observed_at=stamp)
def test_pass_when_loss_below_cap():
 r=assess_daily_loss(snap(Decimal("950"),"2026-11-26T12:00:00Z"),snap(Decimal("1000"),"2026-11-26T00:00:00Z"),DailyLossPolicy(Decimal(".10")))
 assert r.status=="PASS_DAILY_LOSS_REVIEW" and r.loss_amount==Decimal("50")
def test_block_loss_cap_breach():
 r=assess_daily_loss(snap(Decimal("800"),"2026-11-26T12:00:00Z"),snap(Decimal("1000"),"2026-11-26T00:00:00Z"),DailyLossPolicy(Decimal(".10")))
 assert "DAILY_LOSS_FRACTION_LIMIT_EXCEEDED" in r.reason_codes
def test_block_baseline_date_mismatch():
 r=assess_daily_loss(snap(Decimal("990"),"2026-11-26T12:00:00Z"),snap(Decimal("1000"),"2026-11-25T00:00:00Z"),DailyLossPolicy(Decimal(".10")))
 assert "DAILY_BASELINE_DATE_MISMATCH" in r.reason_codes
def test_amount_cap_and_scope_mismatch():
 base=snap(Decimal("1000"),"2026-11-26T00:00:00Z"); cur=snap(Decimal("950"),"2026-11-26T12:00:00Z")
 r=assess_daily_loss(cur,base,DailyLossPolicy(Decimal(".10"),Decimal("25")))
 assert "DAILY_LOSS_AMOUNT_LIMIT_EXCEEDED" in r.reason_codes
