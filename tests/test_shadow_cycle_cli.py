import json
from market_intelligence.shadow_cycle_cli import main
def test_cli(tmp_path,capsys):
 f=tmp_path/"b.json";f.write_text(json.dumps({"as_of":"t","review":{"review_id":"r"},"risk_observation":{},"closed_observations":[]}));assert main(["--bundle",str(f),"--root",str(tmp_path/"o"),"--persist"])==0;assert "persisted_path" in capsys.readouterr().out
