"""Cutoff-aware forecast lifecycle view over the immutable forecast ledger."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from .forecast_ledger import list_forecasts, load_outcomes


def _cutoff(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("cutoff must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def build_forecast_lifecycle_report(root: str | Path, *, as_of: str) -> dict:
    cutoff = _cutoff(as_of)
    entries, counts = [], {}
    for forecast in list_forecasts(root):
        issued = _cutoff(forecast["issued_at"])
        end = _cutoff(forecast["horizon_end_at"])
        outcomes = load_outcomes(root, forecast["forecast_id"])
        visible = [item for item in outcomes if _cutoff(item["evaluated_at"]) <= cutoff]
        latest = max(visible, key=lambda x: (_cutoff(x["evaluated_at"]), x["outcome_id"])) if visible else None
        if latest:
            state = "EVALUATED"
        elif issued > cutoff:
            state = "NOT_YET_ISSUED"
        elif end > cutoff:
            state = "HORIZON_OPEN"
        else:
            state = "AWAITING_EVALUATION"
        counts[state] = counts.get(state, 0) + 1
        scenario = forecast.get("scenario", {})
        assumptions = forecast.get("assumptions", {})
        scenario_id = scenario.get("scenario_id") if isinstance(scenario, dict) else None
        scenario_id = scenario_id or (assumptions.get("scenario_id") if isinstance(assumptions, dict) else None)
        entries.append({"forecast_id": forecast["forecast_id"], "record_type": forecast["record_type"],
            "instrument": forecast["instrument"], "timeframe": forecast["timeframe"],
            "issued_at": forecast["issued_at"], "horizon_end_at": forecast["horizon_end_at"],
            "scenario_id": scenario_id, "lifecycle_state": state,
            "latest_outcome_status": latest.get("outcome_status") if latest else None,
            "latest_evaluated_at": latest.get("evaluated_at") if latest else None,
            "visible_outcome_version_count": len(visible),
            "stored_outcome_version_count": len(outcomes)})
    entries.sort(key=lambda x: (_cutoff(x["issued_at"]), x["forecast_id"]))
    return {"schema_version": "forecast-lifecycle-report/0.2.0",
        "as_of": cutoff.isoformat().replace("+00:00", "Z"), "forecast_count": len(entries),
        "lifecycle_counts": dict(sorted(counts.items())), "records": entries,
        "limitations": ["Lifecycle inventory only; does not infer execution or profitability.",
            "Outcome visibility is cutoff-aware; future evaluations are not used in state classification.",
            "Awaiting evaluation is not assumed failed; absence of outcome is not a market outcome."]}
