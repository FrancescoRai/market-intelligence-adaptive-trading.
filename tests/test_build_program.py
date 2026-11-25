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


def test_report_computes_topological_order_and_dependency_path():
    report = build_program_report()
    order = report["topological_order"]
    positions = {pid: index for index, pid in enumerate(order)}
    for package in report["packages"]:
        for dependency in package["dependencies"]:
            assert positions[dependency] < positions[package["package_id"]]
    assert report["critical_path"]
    assert report["dependency_depth"] == len(report["critical_path"])


def test_rejects_dependency_cycle():
    a = WorkPackage("a", "TEST", "A", ("b",), ("criterion",))
    b = WorkPackage("b", "TEST", "B", ("a",), ("criterion",))
    try:
        build_program_report((a, b))
    except BuildProgramError as exc:
        assert "cycle" in str(exc)
    else:
        raise AssertionError("dependency cycle should be rejected")


def test_empty_program_report_is_valid_and_not_authorized():
    report = build_program_report(())
    assert report["package_count"] == 0
    assert report["critical_path"] == []
    assert report["execution_authorized"] is False
