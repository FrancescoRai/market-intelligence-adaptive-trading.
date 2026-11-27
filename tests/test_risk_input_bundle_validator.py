from market_intelligence.risk_input_bundle_validator import validate_candidate_risk_input_bundle
def test_missing_bundle_fail_closed():
 r=validate_candidate_risk_input_bundle(None)
 assert r["status"]=="BLOCKED" and "RISK_INPUTS_NOT_SUPPLIED" in r["reason_codes"]
 assert r["execution_authorized"] is False
def test_bundle_missing_keys():
 r=validate_candidate_risk_input_bundle({"account":object()})
 assert r["status"]=="BLOCKED" and len(r["missing"])==5
def test_wrong_types_blocked():
 bundle={k:object() for k in ("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")}
 r=validate_candidate_risk_input_bundle(bundle)
 assert r["status"]=="BLOCKED"
 assert len(r["reason_codes"])==6
 assert r["execution_authorized"] is False
