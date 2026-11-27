from src.market_intelligence.methodology_evidence_coverage import assess_methodology_evidence

def test_required_coverage_conflict_and_future_filter():
 rows=[{"methodology":"PRICE_ACTION","evidence_id":"b","type":"closed_bars","source":"s","available_at":"2026-01-01T00:00:00Z","bias":"BULLISH"},{"methodology":"PRICE_ACTION","evidence_id":"s","type":"structure","source":"s","available_at":"2026-01-01T00:00:00Z","bias":"BEARISH"},{"methodology":"PRICE_ACTION","evidence_id":"f","type":"structure","source":"s","available_at":"2026-02-01T00:00:00Z","bias":"BULLISH"}]
 r=assess_methodology_evidence(rows,as_of="2026-01-02T00:00:00Z")
 p=next(x for x in r["methodologies"] if x["methodology"]=="PRICE_ACTION")
 assert p["status"]=="CONFLICT"
 assert p["excluded_future_count"]==1

def test_missing_evidence_insufficient():
 r=assess_methodology_evidence([],as_of="2026-01-02T00:00:00Z")
 assert all(x["status"]=="INSUFFICIENT" for x in r["methodologies"])
