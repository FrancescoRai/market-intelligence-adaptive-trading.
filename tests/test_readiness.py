from market_intelligence.readiness import evaluate_readiness, ReadinessError
from market_intelligence.build_program import WorkPackage


def test_empty_evidence_is_not_ready_and_fail_closed():
    report = evaluate_readiness({})
    assert report["overall_status"] == "NOT_READY"
    assert report["execution_authorized"] is False
    assert report["verified_package_count"] == 0


def test_package_verification_requires_explicit_verified_evidence():
    packages = (WorkPackage("a", "TEST", "A", (), ("criterion one",)),)
    pending = evaluate_readiness({"a": {"criteria": {"criterion one": [{"ref": "file://x", "verified": False}]}}}, packages)
    assert pending["packages"][0]["status"] == "IN_PROGRESS"
    verified = evaluate_readiness({"a": {"criteria": {"criterion one": [{"ref": "commit:abc", "verified": True}]}}}, packages)
    assert verified["packages"][0]["status"] == "VERIFIED"
    assert verified["overall_status"] == "READY_FOR_REVIEW"
    assert verified["execution_authorized"] is False


def test_dependency_blocks_downstream_package():
    packages = (
        WorkPackage("a", "TEST", "A", (), ("a criterion",)),
        WorkPackage("b", "TEST", "B", ("a",), ("b criterion",)),
    )
    evidence = {"b": {"criteria": {"b criterion": [{"ref": "doc", "verified": True}]}}}
    report = evaluate_readiness(evidence, packages)
    states = {x["package_id"]: x["status"] for x in report["packages"]}
    assert states["a"] == "NOT_STARTED"
    assert states["b"] == "BLOCKED"


def test_rejects_unknown_package_and_criterion():
    packages = (WorkPackage("a", "TEST", "A", (), ("criterion",)),)
    for evidence in ({"unknown": {}}, {"a": {"criteria": {"other": []}}}):
        try:
            evaluate_readiness(evidence, packages)
        except ReadinessError:
            pass
        else:
            raise AssertionError("invalid evidence input should be rejected")


def test_readiness_supports_generator_package_input():
    packages = (p for p in (WorkPackage("g", "TEST", "G", (), ("criterion",)),))
    report = evaluate_readiness({}, packages)
    assert report["package_count"] == 1
