from src.market_intelligence.no_trade_episode_ledger import *
def test_append_and_duplicate(tmp_path):
 e=record_episode(instrument="XAUUSD",session_id="s1",as_of="2026-11-27T10:00:00+01:00",reason="no edge")
 assert append_episode(tmp_path,e)["status"]=="APPENDED"
 assert append_episode(tmp_path,e)["status"]=="DUPLICATE"
 assert len(list_episodes(tmp_path))==1
def test_identity_hash_stable():
 args=dict(instrument="X",session_id="s",as_of="2026-01-01T00:00:00+00:00",reason="r")
 assert record_episode(**args)["episode_id"]==record_episode(**args)["episode_id"]
