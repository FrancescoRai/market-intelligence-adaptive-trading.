from src.market_intelligence.cross_asset_dependence_engine import analyze_cross_asset_dependence

def test_future_observations_excluded_and_alignment_used():
 a=[{"time":f"2026-01-0{i}T00:00:00Z","close":100+i} for i in range(1,6)]
 b=[{"time":f"2026-01-0{i}T00:00:00Z","close":200+i*2} for i in range(1,6)]
 b.append({"time":"2026-02-01T00:00:00Z","close":99999})
 result=analyze_cross_asset_dependence({"A":a,"B":b},as_of="2026-01-05T00:00:00Z",window=10,min_observations=3)
 pair=result["pairwise"][0]
 assert pair["aligned_observations"]==4
 assert pair["correlation"] is not None
 assert pair["last_aligned_time"]=="2026-01-05T00:00:00+00:00"

def test_insufficient_samples():
 rows=[{"time":"2026-01-01T00:00:00Z","close":1},{"time":"2026-01-02T00:00:00Z","close":2}]
 r=analyze_cross_asset_dependence({"A":rows,"B":rows},as_of="2026-01-02T00:00:00Z",min_observations=3)
 assert r["pairwise"][0]["status"]=="INSUFFICIENT_ALIGNED_RETURNS"
