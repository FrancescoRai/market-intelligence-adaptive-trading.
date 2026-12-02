import json
from src.market_intelligence.order_intent_cli import main
from src.market_intelligence.offline_order_intent import create_intent
def test_cli_init_transition_and_reconcile(tmp_path,capsys):
 db=tmp_path/"orders.db";path=tmp_path/"intent.json"
 intent=create_intent(intent_id="cli-1",instrument="EURUSD",side="SELL",created_at="2026-12-01T10:00:00Z",decision_id="d",scenario_id="s",order_type="MARKET_REVIEW",quantity=0.1)
 path.write_text(json.dumps(intent),encoding="utf-8")
 assert main(["init","--db",str(db),"--input-json",str(path)])==0
 assert main(["transition","--db",str(db),"--intent-id","cli-1","--to-status","REVIEWED","--at","2026-12-01T10:01:00Z","--reason","operator review","--expected-version","1"])==0
 assert main(["reconcile","--db",str(db),"--as-of","2026-12-01T10:02:00Z"])==0
 assert '"REVIEWED": 1' in capsys.readouterr().out
