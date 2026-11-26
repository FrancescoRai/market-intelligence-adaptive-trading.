"""A-306: operational shadow-intelligence review packet composition.

Offline/local only. Composes the existing cognition cycle with forecast outcome
candidate evaluation and persisted outcome review. Does not persist outcomes or
authorize trading.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .offline_intelligence_cycle import run_offline_intelligence_cycle
from .forecast_outcome_evaluator import evaluate_forecast_thresholds
from .forecast_outcome_review import review_persisted_forecast_outcomes


def _canonical_hash(payload: dict) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _persist_packet(root: Path, packet: dict) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    packet_hash = packet["packet_hash"]
    target = root / f"{packet_hash}.json"
    encoded = json.dumps(packet, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if target.exists():
        if target.read_text(encoding="utf-8") != encoded:
            raise FileExistsError(f"packet collision: {target}")
        return target
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(encoded, encoding="utf-8")
    temporary.replace(target)
    return target


def build_shadow_intelligence_review(*, symbol: str, as_of: str | None = None,
                                    timeframes: tuple[str, ...] = ("M15", "H1", "H4", "D1"),
                                    ledger_root: str | Path | None = None) -> dict:
    """Build a review-only packet from the existing offline cycle and ledgers.

    A failed/absent component is represented explicitly and never treated as a pass.
    """
    cycle = run_offline_intelligence_cycle(symbol=symbol, timeframes=timeframes, as_of=as_of)
    candidate_outcomes = evaluate_forecast_thresholds(symbol=symbol, as_of=cycle["as_of"], ledger_root=ledger_root)
    persisted_review = review_persisted_forecast_outcomes(symbol=symbol, ledger_root=ledger_root,
                                                          dimensions=("timeframe", "model_version"))
    packet = {
        "schema_version": "shadow-intelligence-review/0.1.0",
        "instrument": symbol.upper(),
        "as_of": cycle["as_of"],
        "source_mode": "LOCAL_PARQUET_OFFLINE",
        "cognition_cycle": cycle,
        "candidate_outcome_evaluation": candidate_outcomes,
        "persisted_outcome_review": persisted_review,
        "review_summary": {
            "cognition_status": cycle.get("status", "UNKNOWN"),
            "lineage_verification": cycle.get("lineage_verification"),
            "candidate_outcomes": len(candidate_outcomes.get("evaluated_candidates", [])),
            "pending_outcomes": len(candidate_outcomes.get("pending", [])),
            "already_recorded_outcomes": len(candidate_outcomes.get("skipped", [])),
            "persisted_outcome_records": persisted_review.get("outcome_record_count", 0),
            "forecast_unresolved_count": persisted_review.get("forecast_count_without_outcome", 0),
        },
        "review_only": True,
        "paper_execution_enabled": False,
        "live_trading_enabled": False,
        "execution_authorized": False,
        "blockers": ["NO_EXECUTION_OR_ORDER_SUBMISSION_IN_THIS_WORKFLOW"],
        "limitations": [
            "Outcome candidates are not automatically persisted.",
            "Persisted threshold rates are descriptive and not trading performance.",
            "This packet is not a risk approval or a strategy validation.",
            "Cognition and data-integrity statuses must be inspected; this composition does not convert UNKNOWN into PASS.",
        ],
    }
    packet["packet_hash"] = _canonical_hash(packet)
    return packet


def persist_shadow_intelligence_review(packet: dict, root: str | Path) -> Path:
    """Persist a supplied packet immutably; reject hash mismatch."""
    if not isinstance(packet, dict) or packet.get("schema_version") != "shadow-intelligence-review/0.1.0":
        raise ValueError("invalid shadow review packet")
    supplied = packet.get("packet_hash")
    if not isinstance(supplied, str) or len(supplied) != 64:
        raise ValueError("packet_hash required")
    unhashed = dict(packet)
    unhashed.pop("packet_hash", None)
    if _canonical_hash(unhashed) != supplied:
        raise ValueError("packet hash verification failed")
    return _persist_packet(Path(root), packet)
