from src.market_intelligence.historical_episode_cohort_intelligence import aggregate_episode_cohorts
def _fixture(n=4):
 episodes=[{"episode_id":f"e{i}","market_state":{"regime":"TRENDING","session":"LONDON" if i%2 else "ASIA"}} for i in range(n)]
 reviews={"results":[{"episode_id":f"e{i}","status":"REVIEWED","path_metrics":{"5":{"status":"EVALUATED","return_pct":i-1,"max_excursion_up_pct":i,"max_excursion_down_pct":-i}}} for i in range(n)]}
 return episodes,reviews
def test_overall_single_dimension_and_joint_cohorts():
 episodes,reviews=_fixture()
 out=aggregate_episode_cohorts(episodes,reviews,horizon="5",min_cohort_size=3)
 assert any(x["dimension"]=="ALL" and x["sample_count"]==4 for x in out["cohorts"])
 assert any(x["dimension"]=="regime" and x["cohort"]=="REGIME=TRENDING" for x in out["cohorts"])
 assert any(x["dimension"]=="session" and x["cohort"]=="SESSION=ASIA" for x in out["cohorts"])
 assert any(x["dimension"]=="JOINT_CONTEXT" for x in out["cohorts"])
def test_suppression_and_duplicate_identifiers():
 episodes,reviews=_fixture(1)
 out=aggregate_episode_cohorts(episodes,reviews,horizon="5",min_cohort_size=3)
 assert all(x["status"]=="SUPPRESSED_SMALL_SAMPLE" for x in out["cohorts"])
 episodes,reviews=_fixture(2);episodes.append(episodes[0])
 import pytest
 with pytest.raises(ValueError,match="duplicate episode identifier"):
  aggregate_episode_cohorts(episodes,reviews,horizon="5")
