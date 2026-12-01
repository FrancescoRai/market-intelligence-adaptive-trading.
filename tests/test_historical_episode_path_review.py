from src.market_intelligence.historical_episode_path_review import evaluate_episode_paths


def _bar(t,o,h,l,c): return {"time":t,"open":o,"high":h,"low":l,"close":c}

def test_path_metrics_use_strictly_forward_bars_and_maturity():
    episode={"episode_id":"e1","instrument":"XAUUSD","as_of":"2026-01-01T10:00:00Z"}
    bars=[_bar("2026-01-01T09:00:00Z",100,101,99,100),
          _bar("2026-01-01T10:00:00Z",100,101,99,100),
          _bar("2026-01-01T10:01:00Z",100,102,98,101),
          _bar("2026-01-01T10:02:00Z",101,103,100,102)]
    result=evaluate_episode_paths([episode],{"XAUUSD":bars},as_of="2026-01-01T10:03:00Z",horizons={"2":2,"3":3})
    row=result["results"][0]
    assert row["status"]=="REVIEWED"
    assert row["path_metrics"]["2"]["status"]=="EVALUATED"
    assert row["path_metrics"]["2"]["return_pct"]==2
    assert row["path_metrics"]["3"]["status"]=="NOT_MATURE"
    assert row["anchor_time"]=="2026-01-01T10:00:00+00:00"

def test_future_episode_cutoff_excluded():
    episode={"episode_id":"e2","instrument":"XAUUSD","as_of":"2026-01-01T11:00:00Z"}
    result=evaluate_episode_paths([episode],{"XAUUSD":[]},as_of="2026-01-01T10:30:00Z")
    assert result["results"][0]["status"]=="EPISODE_AFTER_REVIEW_CUTOFF"

def test_duplicate_bar_times_fail_closed():
    episode={"episode_id":"e3","instrument":"XAUUSD","as_of":"2026-01-01T10:00:00Z"}
    bars=[_bar("2026-01-01T10:00:00Z",100,101,99,100),_bar("2026-01-01T10:01:00Z",100,101,99,100),_bar("2026-01-01T10:01:00Z",100,101,99,100)]
    result=evaluate_episode_paths([episode],{"XAUUSD":bars},as_of="2026-01-01T10:02:00Z")
    assert result["results"][0]["status"]=="DUPLICATE_BAR_TIMESTAMPS"
