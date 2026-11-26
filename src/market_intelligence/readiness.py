"""Evidence-driven build readiness evaluation; never authorizes trading."""
from __future__ import annotations

from typing import Any

from .build_program import PACKAGES, build_program_report


class ReadinessError(ValueError):
    pass


VALID_STATES = {"NOT_STARTED", "IN_PROGRESS", "BLOCKED", "VERIFIED"}


def evaluate_readiness(package_evidence: dict[str, dict[str, Any]], packages=PACKAGES) -> dict:
    """Evaluate package status from explicit criterion evidence and dependency states.

    Evidence is supplied by caller, not inferred from files or commits. Every
    criterion must have an evidence item marked verified to close a package.
    """
    package_list = list(packages)
    program = build_program_report(package_list)
    package_defs = {p.package_id: p for p in package_list}
    unknown = set(package_evidence) - set(package_defs)
    if unknown:
        raise ReadinessError(f"unknown package evidence IDs: {sorted(unknown)}")
    report_by_id: dict[str, dict] = {}
    for pid in program["topological_order"]:
        package = package_defs[pid]
        supplied = package_evidence.get(pid, {})
        if not isinstance(supplied, dict):
            raise ReadinessError(f"evidence for {pid} must be an object")
        criterion_evidence = supplied.get("criteria", {})
        if not isinstance(criterion_evidence, dict):
            raise ReadinessError(f"criteria for {pid} must be an object")
        extra = set(criterion_evidence) - set(package.acceptance_criteria)
        if extra:
            raise ReadinessError(f"unknown criteria for {pid}: {sorted(extra)}")
        missing = []
        unverified = []
        for criterion in package.acceptance_criteria:
            items = criterion_evidence.get(criterion, [])
            if not isinstance(items, list):
                raise ReadinessError(f"criterion evidence must be a list: {pid}")
            if not items:
                missing.append(criterion)
                continue
            if not all(isinstance(item, dict) and isinstance(item.get("ref"), str)
                       and item["ref"].strip() and item.get("verified") is True
                       for item in items):
                unverified.append(criterion)
        deps = [report_by_id[d] for d in package.dependencies]
        dependency_blockers = [d["package_id"] for d in deps if d["status"] != "VERIFIED"]
        if dependency_blockers:
            status = "BLOCKED"
        elif missing:
            status = "NOT_STARTED" if not criterion_evidence else "IN_PROGRESS"
        elif unverified:
            status = "IN_PROGRESS"
        else:
            status = "VERIFIED"
        report_by_id[pid] = {
            "package_id": pid, "domain": package.domain, "title": package.title,
            "status": status, "missing_criteria": missing,
            "unverified_criteria": unverified,
            "dependency_blockers": dependency_blockers,
            "criteria_count": len(package.acceptance_criteria),
            "verified_criteria_count": sum(
                1 for c in package.acceptance_criteria
                if criterion_evidence.get(c) and all(
                    isinstance(item, dict) and isinstance(item.get("ref"), str)
                    and item["ref"].strip() and item.get("verified") is True
                    for item in criterion_evidence[c]
                )
            ),
        }
    items = list(report_by_id.values())
    verified = sum(x["status"] == "VERIFIED" for x in items)
    return {
        "schema_version": "readiness-report/0.1.0",
        "package_count": len(items), "verified_package_count": verified,
        "blocked_package_count": sum(x["status"] == "BLOCKED" for x in items),
        "overall_status": "READY_FOR_REVIEW" if items and verified == len(items) else "NOT_READY",
        "packages": items,
        "execution_authorized": False,
        "limitations": [
            "Readiness relies on caller-supplied evidence and does not verify evidence refs externally.",
            "VERIFIED package status means criteria evidence was declared verified, not that runtime or trading validation passed.",
            "This report cannot authorize paper or live trading."
        ],
    }
