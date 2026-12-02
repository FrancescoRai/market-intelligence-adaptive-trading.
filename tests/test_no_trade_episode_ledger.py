import json
import pytest
from src.market_intelligence.no_trade_episode_ledger import *
from src.market_intelligence.no_trade_episode_ledger import NoTradeEpisodeError
def test_append_and_duplicate(tmp_path):
 e=record_episode(instrument="XAUUSD",session_id="s1",as_of="2026-11-27T10:00:00+01:00",reason="no edge")
 assert append_episode(tmp_path,e)["status"]=="APPENDED"
 assert append_episode(tmp_path,e)["status"]=="DUPLICATE"
 assert len(list_episodes(tmp_path))==1
def test_identity_hash_stable():
 args=dict(instrument="X",session_id="s",as_of="2026-01-01T00:00:00+00:00",reason="r")
 assert record_episode(**args)["episode_id"]==record_episode(**args)["episode_id"]

def test_journal_integrity_and_cutoff_reconstruction(tmp_path):
 e=record_episode(instrument="XAUUSD",session_id="s1",as_of="2026-11-27T10:00:00Z",reason="no edge",context_refs=["ctx-1"])
 append_episode(tmp_path,e,recorded_at="2026-11-27T18:00:00Z")
 assert audit_episodes(tmp_path)["status"]=="VALID"
 assert list_episodes(tmp_path,as_of="2026-11-27T17:00:00Z")==[]
 assert len(list_episodes(tmp_path,as_of="2026-11-27T18:00:00Z"))==1

def test_tampered_episode_or_chain_is_rejected(tmp_path):
 e=record_episode(instrument="XAUUSD",session_id="s1",as_of="2026-11-27T10:00:00Z",reason="no edge")
 append_episode(tmp_path,e,recorded_at="2026-11-27T18:00:00Z")
 path=tmp_path/"no_trade_episodes.jsonl"
 row=json.loads(path.read_text());row["reason"]="changed after review";path.write_text(json.dumps(row)+"\n")
 with pytest.raises(NoTradeEpisodeError,match="hash mismatch"):
  list_episodes(tmp_path)

def test_review_must_be_closed_and_linked_to_episode():
 review={"session_id":"session-1","methodology":"Wyckoff","information_cutoff":"2026-11-27T10:00:00Z",
  "evaluation_end":"2026-11-27T18:00:00Z","outcome":"NOT_TESTABLE","observations":[],"limits":["missing intraday data"]}
 episode=record_episode(instrument="XAUUSD",session_id="session-1",as_of="2026-11-27T10:00:00Z",reason="NO_SETUP",
  missed_opportunity_review=review,reviewed_at="2026-11-27T18:01:00Z")
 assert episode["missed_opportunity_review"]["outcome"]=="NOT_TESTABLE"
 with pytest.raises(NoTradeEpisodeError):
  record_episode(instrument="XAUUSD",session_id="session-1",as_of="2026-11-27T10:00:00Z",reason="NO_SETUP",
   missed_opportunity_review={**review,"session_id":"other"},reviewed_at="2026-11-27T18:01:00Z")

def test_cli_records_lists_and_verifies(tmp_path,capsys):
 from src.market_intelligence.no_trade_episode_cli import main
 input_path=tmp_path/"episode.json"
 input_path.write_text(json.dumps({"instrument":"XAUUSD","session_id":"session-1","as_of":"2026-11-27T10:00:00Z",
  "reason":"NO_SETUP","context_refs":["decision-1"]}))
 assert main(["record","--ledger-dir",str(tmp_path/"ledger"),"--input-json",str(input_path),"--recorded-at","2026-11-27T18:00:00Z"])==0
 assert json.loads(capsys.readouterr().out)["status"]=="APPENDED"
 assert main(["verify","--ledger-dir",str(tmp_path/"ledger")])==0
 assert json.loads(capsys.readouterr().out)["status"]=="VALID"
 assert main(["list","--ledger-dir",str(tmp_path/"ledger"),"--as-of","2026-11-27T18:00:00Z"])==0
 assert len(json.loads(capsys.readouterr().out)["episodes"])==1
