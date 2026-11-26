from decimal import Decimal
from src.market_intelligence.currency_exposure_contract import FxConversionSnapshot,convert_currency_exposure

def test_direct_conversion():
 fx=FxConversionSnapshot("EUR","USD",Decimal("1.1"),"2026-11-26T10:00:00Z","test","fx1")
 r=convert_currency_exposure({"USD":Decimal("100"),"EUR":Decimal("10")},"EUR",(fx,),"2026-11-26T10:01:00Z")
 assert r.status=="PASS_FOR_RISK_REVIEW"
 assert r.converted_account_exposure==Decimal("10")+Decimal("100")/Decimal("1.1")

def test_missing_conversion_blocks_without_partial_total():
 r=convert_currency_exposure({"JPY":Decimal("5")},"EUR",(),"2026-11-26T10:00:00Z")
 assert r.status=="BLOCKED"
 assert r.converted_account_exposure is None
