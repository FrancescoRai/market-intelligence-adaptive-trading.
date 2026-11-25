"""System-wide build program and dependency gate registry (planning-only)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


class BuildProgramError(ValueError):
    pass


@dataclass(frozen=True)
class WorkPackage:
    package_id: str
    domain: str
    title: str
    dependencies: tuple[str, ...]
    acceptance_criteria: tuple[str, ...]
    gate: str = "OPEN"


PACKAGES = (
    WorkPackage("WP-DATA-01", "DATA", "Broker and instrument specification registry", (), ("Instrument contract metadata captured and versioned", "Broker symbol mapping is explicit", "Unknown metadata is not guessed")),
    WorkPackage("WP-DATA-02", "DATA", "Data quality and point-in-time controls", ("WP-DATA-01",), ("UTC timestamps and source lineage recorded", "Duplicate and gap checks available", "Future data leakage checks enforced")),
    WorkPackage("WP-RESEARCH-01", "RESEARCH", "Source acquisition and evidence lifecycle", (), ("Sources versioned with provenance", "Claims retain evidence and limitations", "Review and acquisition states remain distinct")),
    WorkPackage("WP-MI-01", "INTELLIGENCE", "Unified market state and cross-domain context", ("WP-DATA-02", "WP-RESEARCH-01"), ("Market state is timestamped", "Cross-source conflicts are preserved", "Evidence freshness is explicit")),
    WorkPackage("WP-METHOD-01", "METHOD", "Methodology evidence and adapter gate", ("WP-RESEARCH-01", "WP-MI-01"), ("Method concepts are source-grounded", "Method evidence and limitations are explicit", "Pre-adapter gate passes")),
    WorkPackage("WP-SCENARIO-01", "SCENARIO", "Scenario construction and invalidation", ("WP-MI-01", "WP-METHOD-01"), ("Alternative scenarios represented", "Triggers and invalidations explicit", "No scenario auto-generates an order")),
    WorkPackage("WP-FORECAST-01", "FORECAST", "Forecast horizon and outcome evaluation", ("WP-SCENARIO-01", "WP-DATA-02"), ("Forecast cutoff and horizon immutable", "Outcome evaluation reproducible", "Out-of-sample status explicit")),
    WorkPackage("WP-RISK-01", "RISK", "Deterministic risk policy and veto engine", ("WP-DATA-01", "WP-DATA-02"), ("Risk constraints deterministic", "Missing inputs fail closed", "Decision cannot bypass risk veto")),
    WorkPackage("WP-DECISION-01", "DECISION", "Evidence-weighted decision and abstention", ("WP-SCENARIO-01", "WP-FORECAST-01", "WP-RISK-01"), ("Evidence conflicts visible", "Abstention/no-trade supported", "Decision trace immutable")),
    WorkPackage("WP-REPLAY-01", "VALIDATION", "Causal replay and walk-forward evaluation", ("WP-DATA-02", "WP-FORECAST-01", "WP-RISK-01"), ("Chronological split enforced", "Cost model and limitations included", "No test-set tuning")),
    WorkPackage("WP-PAPER-01", "PAPER", "Paper execution and reconciliation", ("WP-DECISION-01", "WP-REPLAY-01"), ("Simulated execution and costs logged", "Position and order states reconciled", "Kill switch and limits tested")),
    WorkPackage("WP-MONITOR-01", "MONITORING", "Monitoring, incident and drift controls", ("WP-PAPER-01",), ("Drift and data failures monitored", "Alerts are actionable", "Recovery and audit logs tested")),
    WorkPackage("WP-ADAPTER-01", "EXECUTION", "MT5 adapter progression from read-only to gated execution", ("WP-RISK-01", "WP-PAPER-01", "WP-MONITOR-01"), ("Read-only and paper gates verified", "Execution adapter separately authorized", "Live mode disabled by default")),
)


def build_program_report(packages: Iterable[WorkPackage] = PACKAGES) -> dict:
    items = list(packages)
    ids = [p.package_id for p in items]
    if len(ids) != len(set(ids)):
        raise BuildProgramError("duplicate package IDs")
    known = set(ids)
    for p in items:
        if not p.package_id or not p.domain or not p.title or not p.acceptance_criteria:
            raise BuildProgramError("package fields and acceptance criteria required")
        missing = set(p.dependencies) - known
        if missing:
            raise BuildProgramError(f"unknown dependencies for {p.package_id}: {sorted(missing)}")
        if p.package_id in p.dependencies:
            raise BuildProgramError(f"self dependency: {p.package_id}")
    return {
        "schema_version": "build-program/0.1.0",
        "package_count": len(items),
        "domains": sorted({p.domain for p in items}),
        "packages": [
            {"package_id": p.package_id, "domain": p.domain, "title": p.title,
             "dependencies": list(p.dependencies), "acceptance_criteria": list(p.acceptance_criteria),
             "gate": p.gate, "status": "PLANNED_NOT_VERIFIED"}
            for p in items
        ],
        "critical_path": ["WP-DATA-01", "WP-DATA-02", "WP-MI-01", "WP-SCENARIO-01", "WP-RISK-01", "WP-DECISION-01", "WP-REPLAY-01", "WP-PAPER-01", "WP-MONITOR-01", "WP-ADAPTER-01"],
        "execution_authorized": False,
        "limitations": ["Registry is an operational planning scaffold; package status is not evidence of implementation.", "Live execution remains disabled."],
    }
