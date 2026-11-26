from src.market_intelligence.risk_reason_code_registry import normalize_reason_codes, resolve_reason_code

def test_normalized_codes_are_deduplicated_and_severity_ordered():
    out=normalize_reason_codes(["UNKNOWN_X","PROJECTED_FREE_MARGIN_BELOW_POLICY","LEDGER_CORRUPT","LEDGER_CORRUPT"])
    assert [x["code"] for x in out]==["LEDGER_CORRUPT","PROJECTED_FREE_MARGIN_BELOW_POLICY","UNKNOWN_X"]
    assert out[0]["severity"]=="CRITICAL"
    assert out[-1]["severity"]=="WARNING"

def test_unknown_code_retained_as_warning():
    item=resolve_reason_code("FUTURE_CODE")
    assert item.code=="FUTURE_CODE"
    assert item.severity=="WARNING"
