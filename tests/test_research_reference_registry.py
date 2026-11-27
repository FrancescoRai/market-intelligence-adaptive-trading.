from src.market_intelligence.research_reference_registry import build_reference_entry,validate_reference_registry

def test_valid_reference_and_hash():
 e=build_reference_entry(reference_id="zipline",repository_url="https://github.com/quantopian/zipline",pattern="event-driven replay",target_workstream="replay")
 assert len(e["reference_hash"])==64
 assert validate_reference_registry([e])["status"]=="VALID"

def test_duplicate_ids_invalid():
 e=build_reference_entry(reference_id="x",repository_url="url",pattern="pattern",target_workstream="target")
 assert "DUPLICATE_REFERENCE_ID" in [i["issue"] for i in validate_reference_registry([e,e])["issues"]]

def test_adopted_requires_license_review():
 e=build_reference_entry(reference_id="x",repository_url="url",pattern="pattern",target_workstream="target",review_status="ADOPTED")
 assert "ADOPTION_LICENSE_NOT_REVIEWED" in [i["issue"] for i in validate_reference_registry([e])["issues"]]

def test_missing_required_field_invalid():
 e=build_reference_entry(reference_id="x",repository_url="url",pattern="pattern",target_workstream="target")
 del e["limitations"]
 assert validate_reference_registry([e])["status"]=="INVALID"
