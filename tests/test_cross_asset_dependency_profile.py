from src.market_intelligence.cross_asset_dependency_profile import build_dependency_profile

def test_windows_and_beta_causal_cutoff():
 a=[{"time":f"2026-01-{i:02d}T00:00:00Z","close":100+i} for i in range(1,8)]
 b=[{"time":f"2026-01-{i:02d}T00:00:00Z","close":200+2*i} for i in range(1,8)]
 b.append({"time":"2026-02-01T00:00:00Z","close":100000})
 r=build_dependency_profile({"A":a,"B":b},as_of="2026-01-07T00:00:00Z",windows=(3,5),min_samples=3)
 ab=next(x for x in r["pairwise"] if x["asset_a"]=="A" and x["asset_b"]=="B")
 assert ab["windows"]["3"]["correlation"] is not None
 assert ab["windows"]["5"]["beta_a_on_b"] is not None
 assert ab["windows"]["3"]["last_time"]=="2026-01-07T00:00:00+00:00"
