from pathlib import Path
import json
from market_intelligence.runtime_forecast_outcome_rollup import evaluate_saved_shadow_forecasts

def test_rollup_skips_current_packet_and_evaluates_prior(tmp_path):
 packet={"instrument":"EURUSD","as_of":"2025-01-01T00:00:00Z","packet_hash":"p","conditional_forecasts":{"forecasts":[{"forecast_id":"f","instrument":"EURUSD","timeframe":"H1","horizon":"1_BAR","reference_bar_time":"2025-01-01T00:00:00Z","source_available_at":"2025-01-01T00:00:00Z","issued_at":"2025-01-01T00:00:00Z","available_at":"2025-01-01T00:00:00Z","reference_price":1.0,"conditional_range":{"lower":.9,"upper":1.1}}]}}
 (tmp_path/"old.json").write_text(json.dumps(packet))
 bars={"H1":[{"time":"2025-01-01T01:00:00Z","open":1.0,"high":1.02,"low":.99,"close":1.01},{"time":"2025-01-01T02:00:00Z","open":1.01,"high":1.03,"low":.98,"close":1.02}]}
 out=evaluate_saved_shadow_forecasts(root=tmp_path,bars_by_timeframe=bars,as_of="2025-01-01T02:00:00Z",instrument="EURUSD")
 assert out["evaluated_total"]==1
 out2=evaluate_saved_shadow_forecasts(root=tmp_path,bars_by_timeframe=bars,as_of="2025-01-01T00:00:00Z",instrument="EURUSD")
 assert out2["status"]=="EMPTY"
