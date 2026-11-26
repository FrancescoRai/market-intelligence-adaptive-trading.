from market_intelligence.adaptive_review import aggregate_by_dimension
def test_group_missing():
 r=aggregate_by_dimension([{"methodology":"A","status":"CLOSED","net_r":1},{"status":"CLOSED","net_r":2}],"methodology");assert r["group_count"]==1 and r["missing_dimension_count"]==1
