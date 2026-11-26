from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.drawdown_risk_guard import DrawdownPolicy,assess_drawdown
from market_intelligence.risk_snapshots import build_account_snapshot
COMMON={"source":"test","broker":"b","server":"s","account_scope":"acct","received_at":"2026-11-26T12:00:01Z","freshness_status":"FRESH"}
def snap(eq,stamp):
 return build_account_snapshot(SimpleNamespace(currency="USD",balance=eq,equity=eq,margin=0,margin_free=eq,margin_level=None,leverage=100),**COMMON,observed_at=stamp)
def test_drawdown_pass():
 r=assess_drawdown(snap(Decimal("950"),"2026-11-26T12:00:00Z"),snap(Decimal("1000"),"2026-11-25T00:00:00Z"),DrawdownPolicy(Decimal(".10")))
 assert r.status=="PASS_DRAWDOWN_REVIEW" and r.drawdown_amount==Decimal("50")
def test_drawdown_breach():
 r=assess_drawdown(snap(Decimal("800"),"2026-11-26T12:00:00Z"),snap(Decimal("1000"),"2026-11-25T00:00:00Z"),DrawdownPolicy(Decimal(".10")))
 assert "DRAWDOWN_FRACTION_LIMIT_EXCEEDED" in r.reason_codes
def test_high_water_after_current_rejected():
 r=assess_drawdown(snap(Decimal("900"),"2026-11-25T00:00:00Z"),snap(Decimal("1000"),"2026-11-26T00:00:00Z"),DrawdownPolicy(Decimal(".10")))
 assert "HIGH_WATER_SNAPSHOT_AFTER_CURRENT" in r.reason_codes
