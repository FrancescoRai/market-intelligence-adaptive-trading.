from decimal import Decimal
from src.market_intelligence.currency_exposure_contract import FxConversionSnapshot,convert_currency_exposure

def test_inverse_rate_used_and_provenance_retained():
 fx=FxConversionSnapshot("EUR","USD",Decimal("1.25"),"2026-11-26T10:00:00Z","provider","fx-inverse")
 r=convert_currency_exposure({"USD":Decimal("125")},"EUR",(fx,),"2026-11-26T10:00:30Z")
 assert r.status=="PASS_FOR_RISK_REVIEW"
 assert r.converted_account_exposure==Decimal("100")
 assert r.used_fx_snapshot_ids==("fx-inverse",)

def test_future_rate_rejected():
 fx=FxConversionSnapshot("EUR","USD",Decimal("1.25"),"2026-11-26T10:02:00Z","provider","fx-future")
 r=convert_currency_exposure({"USD":Decimal("125")},"EUR",(fx,),"2026-11-26T10:00:00Z")
 assert r.status=="BLOCKED"

def test_zero_rate_rejected():
 fx=FxConversionSnapshot("EUR","USD",Decimal("0"),"2026-11-26T10:00:00Z","provider","fx-zero")
 r=convert_currency_exposure({"USD":Decimal("125")},"EUR",(fx,),"2026-11-26T10:00:00Z")
 assert r.status=="BLOCKED"
