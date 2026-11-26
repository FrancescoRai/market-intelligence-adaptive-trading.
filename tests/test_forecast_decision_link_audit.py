from market_intelligence.forecast_decision_link_audit import audit_forecast_decision_links


def test_empty_audit_is_clean(tmp_path):
 result=audit_forecast_decision_links(tmp_path)
 assert result["status"]=="CLEAN"
 assert result["unreferenced_forecast_ids"]==[]\n assert result["link_coverage"] is None\n assert result["unreferenced_count"]==0
