from market_intelligence.feedback_guard import assess_feedback
def test_guarded():
 r=assess_feedback({"sample_count":100,"mean_net_r":1,"group_count":4});assert r["status"]=="BLOCKED" and not r["parameter_updates_permitted"]
