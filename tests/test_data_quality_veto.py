from market_intelligence.data_quality_veto import evaluate_data_quality_veto
def test_quality_veto_blocks_missing_tf():
 p=evaluate_data_quality_veto({"status":"INSUFFICIENT_DATA","quality":{},"continuity":{},"timeframes":{}},required_timeframes=("M15",))
 assert p["status"]=="BLOCKED" and p["blockers"]


def _complete_context():
 return {
  "status":"AVAILABLE","instrument":"EURUSD","as_of":"2026-11-28T10:00:00Z",
  "quality":{"H1":{"accepted":True,"rows":100,"errors":[],"warnings":[]}},
  "continuity":{"H1":{"timeframe":"H1","expected_seconds":3600,"rows":100,"missing_intervals":0,"largest_gap_seconds":0,"gap_pairs":[],"warnings":[]}},
  "timeframes":{"H1":{"latest_available_bar":"2026-11-28T09:00:00Z","latest_available_at":"2026-11-28T10:00:00Z"}},
 }


def test_quality_veto_accepts_real_continuity_report_shape():
 p=evaluate_data_quality_veto(_complete_context(),required_timeframes=("H1",))
 assert p["status"]=="PASS"
 assert p["blockers"]==[]


def test_quality_veto_does_not_invent_continuity_status_field():
 context=_complete_context()
 # inspect_bar_continuity exposes missing_intervals/warnings, not a status member.
 assert "status" not in context["continuity"]["H1"]
 p=evaluate_data_quality_veto(context,required_timeframes=("H1",))
 assert p["status"]=="PASS"


def test_quality_veto_blocks_missing_continuity_and_availability_contract():
 context=_complete_context()
 context["continuity"]={}
 context["timeframes"]["H1"].pop("latest_available_at")
 p=evaluate_data_quality_veto(context,required_timeframes=("H1",))
 assert p["status"]=="BLOCKED"
 assert "CONTINUITY_REPORT_MISSING:H1" in p["blockers"]
 assert "AVAILABLE_TIMESTAMP_MISSING:H1" in p["blockers"]


def test_quality_veto_warns_on_unclassified_continuity_gaps():
 context=_complete_context()
 context["continuity"]["H1"]["missing_intervals"]=2
 context["continuity"]["H1"]["warnings"]=["Calendar classification unavailable"]
 p=evaluate_data_quality_veto(context,required_timeframes=("H1",))
 assert p["status"]=="PASS_WITH_WARNINGS"
 assert "CONTINUITY_REQUIRES_REVIEW:H1" in p["warnings"]


def test_ohlc_warnings_are_propagated_to_review_status():
 context=_complete_context()
 context["quality"]["H1"]["warnings"]=["One or more bars have zero range"]
 p=evaluate_data_quality_veto(context,required_timeframes=("H1",))
 assert p["status"]=="PASS_WITH_WARNINGS"
 assert "OHLC_QUALITY_REQUIRES_REVIEW:H1" in p["warnings"]
