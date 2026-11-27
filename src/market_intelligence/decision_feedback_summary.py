"""Descriptive feedback summaries for completed and immature shadow decision records."""
import hashlib
import json
from collections import defaultdict


SCHEMA = "decision-feedback-summary/0.2.0"


def _hash(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def summarize_decision_feedback(records, *, as_of):
    groups = defaultdict(lambda: {
        "count": 0,
        "aligned": 0,
        "mature": 0,
        "immature": 0,
        "unclassified": 0,
    })
    for record in records or []:
        if not isinstance(record, dict):
            continue
        record_as_of = record.get("as_of") or record.get("decision_as_of")
        if not isinstance(record_as_of, str) or record_as_of > str(as_of):
            continue
        key = (
            str(record.get("classification", "UNKNOWN")),
            str(record.get("timeframe", "UNKNOWN")),
            str(record.get("regime", "UNKNOWN")),
        )
        group = groups[key]
        group["count"] += 1
        if record.get("status") == "MATURE":
            group["mature"] += 1
            if record.get("alignment") is True:
                group["aligned"] += 1
        else:
            group["unclassified"] += 1
            if record.get("status") == "IMMATURE":
                group["immature"] += 1

    rows = [
        {
            "classification": key[0],
            "timeframe": key[1],
            "regime": key[2],
            **values,
            "alignment_rate": values["aligned"] / values["mature"] if values["mature"] else None,
        }
        for key, values in sorted(groups.items())
    ]
    payload = {
        "schema_version": SCHEMA,
        "as_of": as_of,
        "group_count": len(rows),
        "groups": rows,
        "interpretation": "DESCRIPTIVE_NOT_PREDICTIVE",
        "limitations": [
            "Observational cohort summary; selection and dependence bias remain.",
            "Immature records are retained and are not counted as mature failures.",
            "No calibrated forecasts or profitability inference.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    payload["summary_hash"] = _hash(payload)
    return payload
