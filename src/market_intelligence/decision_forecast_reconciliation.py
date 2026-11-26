"""Cross-ledger reconciliation view for Decision Memory and Forecast Ledger.

The report is read-only: it detects missing, mismatched and matured links without
mutating immutable source records or inferring execution.
"""
from __future__ import annotations

from datetime import datetime, timezone

from .decision_memory import list_decisions
from .forecast_ledger import list_forecasts, load_outcomes


def build_decision_forecast_reconciliation(memory_root, forecast_root=None, *,
                                          instrument=None, as_of=None):
    forecast_root = forecast_root if forecast_root is not None else memory_root
    decisions = list_decisions(memory_root, instrument=instrument,
                               forecast_root=forecast_root)
    forecasts = list_forecasts(forecast_root)
    forecast_by_id = {item["forecast_id"]: item for item in forecasts}
    cutoff = None
    if as_of is not None:
        if not isinstance(as_of, str) or not as_of.strip():
            raise ValueError("as_of must be a timezone-aware ISO timestamp")
        try:
            parsed = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("as_of must be a valid ISO timestamp") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("as_of must include timezone")
        cutoff = parsed.astimezone(timezone.utc)
    if cutoff is not None:
        decisions = [item for item in decisions if datetime.fromisoformat(item["decision_at"].replace("Z", "+00:00")).astimezone(timezone.utc) <= cutoff]
    forecast_lifecycle = []
    outcome_cache = {}
    for forecast in forecasts:
        issued_dt = datetime.fromisoformat(forecast["issued_at"].replace("Z", "+00:00")).astimezone(timezone.utc)
        horizon_dt = datetime.fromisoformat(forecast["horizon_end_at"].replace("Z", "+00:00")).astimezone(timezone.utc)
        all_outcomes = load_outcomes(forecast_root, forecast["forecast_id"])
        visible = [item for item in all_outcomes if cutoff is None or datetime.fromisoformat(item["evaluated_at"].replace("Z", "+00:00")).astimezone(timezone.utc) <= cutoff]
        outcome_cache[forecast["forecast_id"]] = visible
        mature = cutoff is not None and cutoff >= horizon_dt
        issued_visible = cutoff is None or issued_dt <= cutoff
        forecast_lifecycle.append({
            "forecast_id": forecast["forecast_id"],
            "record_type": forecast["record_type"],
            "issued_at": forecast["issued_at"],
            "horizon_end_at": forecast["horizon_end_at"],
            "outcome_count": len(visible),
            "lifecycle_status": "NOT_YET_ISSUED" if not issued_visible else
                                "MATURED_UNEVALUATED" if mature and not visible else
                                "MATURED_WITH_OUTCOME" if mature else
                                "OUTCOME_RECORDED" if visible else "AWAITING_MATURITY",
        })
    rows, issues = [], []
    referenced_ids = set()
    for decision in decisions:
        refs = decision.get("forecast_refs", [])
        row_links = []
        decision_ref_ids = set()
        decision_scenario_ids = {item.get("scenario_id") for item in decision.get("scenario_refs", []) if isinstance(item, dict)}
        for ref in refs:
            forecast_id = ref["forecast_id"]
            if forecast_id in decision_ref_ids:
                issues.append({"type": "DUPLICATE_FORECAST_REFERENCE", "decision_id": decision["decision_id"], "forecast_id": forecast_id})
                row_links.append({"forecast_id": forecast_id, "status": "DUPLICATE_REFERENCE"})
                continue
            decision_ref_ids.add(forecast_id)
            referenced_ids.add(forecast_id)
            forecast = forecast_by_id.get(forecast_id)
            if forecast is None:
                issue = {"type": "MISSING_FORECAST", "decision_id": decision["decision_id"],
                         "forecast_id": forecast_id}
                issues.append(issue)
                row_links.append({"forecast_id": forecast_id, "status": "MISSING"})
                continue
            if forecast["instrument"] != decision["instrument"]:
                issues.append({"type": "INSTRUMENT_MISMATCH", "decision_id": decision["decision_id"],
                               "forecast_id": forecast_id})
            if forecast["issued_at"] > decision["decision_at"]:
                issues.append({"type": "FORECAST_AFTER_DECISION", "decision_id": decision["decision_id"],
                               "forecast_id": forecast_id})
            if forecast["information_cutoff"] > decision["information_cutoff"]:
                issues.append({"type": "PIT_CUTOFF_MISMATCH", "decision_id": decision["decision_id"],
                               "forecast_id": forecast_id})
            forecast_scenario_id = forecast.get("scenario", {}).get("scenario_id") if isinstance(forecast.get("scenario"), dict) else None
            if forecast_scenario_id and forecast_scenario_id not in decision_scenario_ids:
                issues.append({"type": "SCENARIO_LINK_MISMATCH", "decision_id": decision["decision_id"],
                               "forecast_id": forecast_id, "scenario_id": forecast_scenario_id})
            outcomes = outcome_cache.get(forecast_id, [])
            row_links.append({"forecast_id": forecast_id, "status": "LINKED",
                              "record_type": forecast["record_type"],
                              "horizon_end_at": forecast["horizon_end_at"],
                              "outcome_count": len(outcomes),
                              "outcome_statuses": sorted(item["outcome_status"] for item in outcomes)})
        rows.append({"decision_id": decision["decision_id"],
                     "instrument": decision["instrument"],
                     "decision_at": decision["decision_at"],
                     "decision_type": decision["decision_type"],
                     "forecast_links": row_links})
    visible_forecasts = [item for item in forecasts if cutoff is None or datetime.fromisoformat(item["issued_at"].replace("Z", "+00:00")).astimezone(timezone.utc) <= cutoff]
    issue_counts = {}
    for issue in issues:
        issue_type = issue.get("type", "UNKNOWN")
        issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
    instrument_summary = {}
    for row in rows:
        summary = instrument_summary.setdefault(row["instrument"], {"decision_count": 0, "linked_count": 0, "missing_count": 0})
        summary["decision_count"] += 1
        for link in row["forecast_links"]:
            if link["status"] == "LINKED":
                summary["linked_count"] += 1
            elif link["status"] == "MISSING":
                summary["missing_count"] += 1
    orphan_forecasts = [item["forecast_id"] for item in visible_forecasts
                        if item["forecast_id"] not in referenced_ids]
    return {
        "schema_version": "decision-forecast-reconciliation/0.1.0",
        "status": "ISSUES_FOUND" if issues else "RECONCILED",
        "decision_count": len(decisions),
        "forecast_count": len(visible_forecasts),
        "linked_forecast_count": len(referenced_ids.intersection(forecast_by_id)),
        "missing_forecast_count": sum(issue["type"] == "MISSING_FORECAST" for issue in issues),
        "issue_count": len(issues),
        "issue_counts": dict(sorted(issue_counts.items())),\n        "instrument_summary": dict(sorted(instrument_summary.items())),\n        "issues": issues,
        "decisions": rows,
        "unreferenced_forecast_ids": orphan_forecasts,
        "as_of": as_of,
        "matured_unevaluated_count": sum(item["lifecycle_status"] == "MATURED_UNEVALUATED" for item in forecast_lifecycle),
        "forecast_lifecycle": forecast_lifecycle,
        "lifecycle_counts": {status: sum(item["lifecycle_status"] == status for item in forecast_lifecycle) for status in ("NOT_YET_ISSUED", "AWAITING_MATURITY", "MATURED_UNEVALUATED", "MATURED_WITH_OUTCOME", "OUTCOME_RECORDED")},
        "limitations": [
            "Read-only reconciliation; immutable source records are not modified.",
            "Unreferenced forecasts are reported, not assumed invalid.",
            "Forecast and decision linkage does not imply trade authorization or execution."
        ],
    }
