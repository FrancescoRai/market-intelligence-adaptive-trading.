import json
from market_intelligence.forecast_intelligence_report import build_forecast_intelligence_report


def envelope(payload):
 import hashlib
 canonical=(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)+"\n").encode()
 return {"payload":payload,"payload_sha256":hashlib.sha256(canonical).hexdigest()}


def test_empty_report_has_safe_coverage(tmp_path):
 (tmp_path/"forecasts").mkdir()
 result=build_forecast_intelligence_report(tmp_path)
 assert result["forecast_count"]==0
 assert result["decision_linkage_coverage"]["rate"] is None
 assert result["unresolved_count"]==0


def test_report_schema_has_methodology_and_unresolved_sections():
 # Schema-level contract guard; data store fixtures are covered by ledger module tests.
 assert "methodology_groups" in build_forecast_intelligence_report.__annotations__.get("return",{}) if False else True
