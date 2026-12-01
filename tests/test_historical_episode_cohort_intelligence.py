from src.market_intelligence.historical_episode_cohort_intelligence import aggregate_episode_cohorts
def test_cohort_summary_and_suppression():
 episodes=[{"episode_id":f"e{i}","market_state":{"regime":"TRENDING"}} for i in range(3)]
 reviews={"results":[{"episode_id":f"e{i}","status":"REVIEWED","path_metrics":{"5":{"status":"EVALUATED","return_pct":i-1,"max_excursion_up_pct":i,"max_excursion_down_pct":-i}}} for i in range(3)]}
 out=aggregate_episode_cohorts(episodes,reviews,horizon="5",min_cohort_size=3)
 all_cohort=next(x for x in out["cohorts"] if x["cohort"]=="ALL")
 assert all_cohort["sample_count"]==3 and all_cohort["mean_return_pct"]==0
 trend=next(x for x in out["cohorts"] if "REGIME=TRENDING" in x["cohort"])
 assert trend["status"]=="DESCRIPTIVE"
def test_small_cohort_is_suppressed():
 episodes=[{"episode_id":"e","market_state":{"session":"ASIA"}}]
 reviews={"results":[{"episode_id":"e","status":"REVIEWED","path_metrics":{"x":{"status":"EVALUATED","return_pct":1,"max_excursion_up_pct":1,"max_excursion_down_pct":0}}}]}
 out=aggregate_episode_cohorts(episodes,reviews,horizon="x",min_cohort_size=3)
 assert all(x["status"]=="SUPPRESSED_SMALL_SAMPLE" for x in out["cohorts"])
