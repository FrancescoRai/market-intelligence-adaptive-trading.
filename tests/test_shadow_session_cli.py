from market_intelligence.shadow_session_cli import main

def test_cli_event_and_review(tmp_path,capsys):
 root=str(tmp_path)
 assert main(["event","--root",root,"--instrument","EURUSD","--session-id","s","--event-id","e1","--type","START","--occurred-at","2026-01-01T00:00:00Z","--recorded-at","2026-01-01T00:00:01Z"])==0
 assert "EVENT_RECORDED" in capsys.readouterr().out
 assert main(["review","--root",root,"--instrument","EURUSD","--session-id","s"])==0
 assert '"RUNNING"' in capsys.readouterr().out
