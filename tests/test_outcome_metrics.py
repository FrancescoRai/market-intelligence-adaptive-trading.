from market_intelligence.outcome_metrics import calculate_metrics
def test_metrics():
 r=calculate_metrics([{"status":"CLOSED","net_r":2},{"status":"CLOSED","net_r":-1},{"status":"CLOSED","net_r":0},{"status":"OPEN","net_r":99}]);assert r["sample_count"]==3 and r["excluded_count"]==1 and r["mean_net_r"]==1/3 and r["max_drawdown_r_sequence"]==1
