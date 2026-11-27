from src.market_intelligence.outcome_cohort_analysis import summarize_outcome_cohorts

def test_future_outcome_excluded_and_cohort_suppressed():
 rows=[{"record_id":str(i),"decision_at":"2026-01-01T00:00:00Z","outcome_at":"2026-01-02T00:00:00Z","outcome_return":.1,"regime":"TREND","timeframe":"H1","methodology":"PA","bias":"BULL"} for i in range(2)]
 rows.append({"record_id":"f","decision_at":"2026-01-01T00:00:00Z","outcome_at":"2026-02-01T00:00:00Z","outcome_return":1,"regime":"TREND"})
 r=summarize_outcome_cohorts(rows,as_of="2026-01-05T00:00:00Z",min_cohort=5)
 assert r["valid_records"]==2
 assert r["cohorts"][0]["status"]=="LOW_SAMPLE"
 assert r["excluded"][0]["reason"]=="FUTURE_DATA"
