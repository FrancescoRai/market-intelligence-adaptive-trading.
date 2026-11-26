from market_intelligence.shadow_cycle_cli import main
def test_cli_aggregate_sessions(tmp_path,capsys):
 assert main(["aggregate-sessions","--root",str(tmp_path),"--instrument","EURUSD"])==0
 assert '"session_count": 0' in capsys.readouterr().out
