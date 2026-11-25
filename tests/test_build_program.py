from market_intelligence.build_program import PACKAGES, build_program_report, BuildProgramError, WorkPackage


def test_program_report_has_domains_dependencies_and_execution_disabled():
    report = build_program_report()
    assert report["package_count"] >= 10
    assert "RISK" in report["domains"]
    assert "RESEARCH" in report["domains"]
    assert report["execution_authorized"] is False
    assert all(item["status"] == "PLANNED_NOT_VERIFIED" for item in report["packages"])


def test_rejects_unknown_dependency():
    bad = WorkPackage("x", "TEST", "Bad", ("unknown",), ("criterion",))
    try:
        build_program_report((bad,))
    except BuildProgramError:
        pass
    else:
        raise AssertionError("unknown dependency should be rejected")


def test_rejects_duplicate_ids():
    try:
        build_program_report((PACKAGES[0], PACKAGES[0]))
    except BuildProgramError:
        pass
    else:
        raise AssertionError("duplicate IDs should be rejected")
