"""Read-only performance projection for the append-only paper execution journal.

Results are grouped by instrument and expressed in native price-times-quantity
units. They are not account-currency PnL, R multiples, or evidence of trading edge.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from .order_intent_store import OrderIntentEventStore
from .paper_execution_engine import PaperExecutionJournal

SCHEMA = "paper-execution-performance/0.1.0"
_PAPER_STATES = {"PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL", "PAPER_FILLED", "PAPER_CLOSED", "CANCELLED", "EXPIRED"}


class PaperPerformanceError(ValueError):
    """Invalid cutoff or inconsistent order/execution journals."""


def _instant(value: Any) -> datetime:
    if not isinstance(value, str):
        raise PaperPerformanceError("as_of and event timestamps must be ISO strings")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PaperPerformanceError("invalid timestamp") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise PaperPerformanceError("timestamps must include timezone")
    return result.astimezone(timezone.utc)


def _number(value: Any, label: str, *, nonnegative: bool = False) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise PaperPerformanceError(label + " must be a finite decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise PaperPerformanceError(label + " must be a finite decimal") from exc
    if not result.is_finite() or (nonnegative and result < 0):
        raise PaperPerformanceError(label + " is outside its permitted range")
    return result


def _hash(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(rows, key=lambda row: (row["closed_at"], row["intent_id"]))
    values = [Decimal(row["net_realized_pnl_native"]) for row in ordered]
    wins = [value for value in values if value > 0]
    losses = [value for value in values if value < 0]
    gross_profit = sum(wins, Decimal("0"))
    gross_loss = abs(sum(losses, Decimal("0")))
    equity = peak = drawdown = Decimal("0")
    for value in values:
        equity += value
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
    count = len(values)
    return {
        "closed_trade_count": count,
        "wins": len(wins), "losses": len(losses), "breakeven": count - len(wins) - len(losses),
        "win_rate": str(Decimal(len(wins)) / count) if count else None,
        "expectancy_native": str(sum(values, Decimal("0")) / count) if count else None,
        "gross_profit_native": str(gross_profit), "gross_loss_native": str(gross_loss),
        "profit_factor": str(gross_profit / gross_loss) if gross_loss else None,
        "max_drawdown_native": str(drawdown),
    }


def build_paper_execution_performance(*, order_store: OrderIntentEventStore,
                                      journal: PaperExecutionJournal, as_of: str) -> dict[str, Any]:
    """Reconstruct closed and open paper outcomes visible at ``as_of``.

    Any lifecycle mismatch, invalid journal chain, or exit without a matching
    entry quantity blocks the report instead of silently publishing partial
    performance metrics.
    """
    cutoff = _instant(as_of)
    projection = order_store.reconcile(as_of=cutoff.isoformat())
    if projection.get("issues"):
        raise PaperPerformanceError("order intent journal reconciliation has issues")

    closed: list[dict[str, Any]] = []
    open_rows: list[dict[str, Any]] = []
    lineage: list[str] = []
    for item in projection.get("intents", []):
        state = item.get("status")
        if state not in _PAPER_STATES:
            continue
        intent_id = item.get("intent_id")
        intent = item.get("snapshot")
        if not isinstance(intent_id, str) or not isinstance(intent, dict):
            raise PaperPerformanceError("paper intent projection is malformed")
        events = [event for event in journal.events_for(intent_id)
                  if _instant(event["event_at"]) <= cutoff]
        entries = [event for event in events if event["event_type"] == "ENTRY_FILL"]
        exits = [event for event in events if event["event_type"] == "EXIT_FILL"]
        if not entries and not exits:
            if state == "PAPER_CLOSED":
                raise PaperPerformanceError("PAPER_CLOSED intent has no execution fills: " + intent_id)
            if state in {"PAPER_PARTIAL", "PAPER_FILLED"}:
                raise PaperPerformanceError("filled lifecycle has no entry fills: " + intent_id)
            continue
        lineage.extend(event["event_hash"] for event in entries)
        entry_quantity = sum((_number(event["payload"].get("quantity"), "entry quantity", nonnegative=True)
                              for event in entries), Decimal("0"))
        requested_quantity = _number(intent.get("quantity"), "intent quantity", nonnegative=True)
        if entry_quantity > requested_quantity:
            raise PaperPerformanceError("entry fills exceed requested quantity: " + intent_id)
        if state in {"PAPER_FILLED", "PAPER_CLOSED"} and entry_quantity != requested_quantity:
            raise PaperPerformanceError("fully filled lifecycle quantity mismatch: " + intent_id)
        if state == "PAPER_PARTIAL" and not (Decimal("0") < entry_quantity < requested_quantity):
            raise PaperPerformanceError("partial lifecycle quantity mismatch: " + intent_id)
        if state == "PAPER_OPEN" and entry_quantity > 0:
            raise PaperPerformanceError("PAPER_OPEN lifecycle contains fills: " + intent_id)
        exit_quantity = Decimal("0")
        realized = Decimal("0")
        exit_reasons: dict[str, int] = {}
        last_exit_at = None
        for event in exits:
            payload = event["payload"]
            quantity = _number(payload.get("quantity"), "exit quantity", nonnegative=True)
            if quantity <= 0 or payload.get("instrument") != intent.get("instrument") or payload.get("side") != intent.get("side"):
                raise PaperPerformanceError("exit fill identity or quantity mismatch: " + intent_id)
            exit_quantity += quantity
            if exit_quantity > entry_quantity:
                raise PaperPerformanceError("cumulative exits exceed entry fills: " + intent_id)
            remaining = _number(payload.get("remaining_position_quantity"), "remaining position quantity", nonnegative=True)
            if remaining != entry_quantity - exit_quantity:
                raise PaperPerformanceError("exit quantity projection mismatch: " + intent_id)
            realized += _number(payload.get("net_realized_pnl"), "net realized PnL")
            reason = payload.get("reason")
            if reason not in {"STOP_GAP", "STOP_TOUCHED", "TARGET_GAP", "TARGET_TOUCHED"}:
                raise PaperPerformanceError("exit reason is not recognized: " + intent_id)
            exit_reasons[reason] = exit_reasons.get(reason, 0) + 1
            last_exit_at = event["event_at"]
            lineage.append(event["event_hash"])

        open_quantity = entry_quantity - exit_quantity
        if state in {"PAPER_CLOSED", "CANCELLED", "EXPIRED"} and entry_quantity > 0 and open_quantity == 0:
            if entry_quantity <= 0 or open_quantity != 0 or not exits:
                raise PaperPerformanceError("terminal lifecycle does not reconcile to zero position: " + intent_id)
            if last_exit_at is None:
                raise PaperPerformanceError("closed lifecycle is missing exit timestamp: " + intent_id)
            closed.append({
                "intent_id": intent_id, "instrument": intent["instrument"], "side": intent["side"],
                "lifecycle_status": state,
                "closed_at": last_exit_at, "entry_quantity": str(entry_quantity),
                "exit_fill_count": len(exits), "exit_reasons": exit_reasons,
                "net_realized_pnl_native": str(realized),
                "pnl_unit": "native_price_times_quantity",
            })
        elif open_quantity > 0:
            if state not in {"PAPER_PARTIAL", "PAPER_FILLED", "CANCELLED", "EXPIRED"}:
                raise PaperPerformanceError("open position is inconsistent with order lifecycle: " + intent_id)
            open_rows.append({
                "intent_id": intent_id, "instrument": intent["instrument"], "side": intent["side"],
                "order_status": state, "entry_quantity": str(entry_quantity),
                "exit_quantity": str(exit_quantity), "open_quantity": str(open_quantity),
                "unfilled_residual_quantity": str(max(Decimal("0"), requested_quantity - entry_quantity))
                    if state == "PAPER_PARTIAL" else "0",
                "realized_pnl_to_date_native": str(realized), "exit_fill_count": len(exits),
            })
        elif entry_quantity > 0:
            raise PaperPerformanceError("position is fully exited but lifecycle is not PAPER_CLOSED: " + intent_id)

    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in closed:
        groups.setdefault((row["instrument"], row["side"]), []).append(row)
    grouped = []
    for (instrument, side), rows in sorted(groups.items()):
        grouped.append({"instrument": instrument, "side": side, "pnl_unit": "native_price_times_quantity",
                        **_metrics(rows), "trade_ids": [row["intent_id"] for row in sorted(rows, key=lambda x: (x["closed_at"], x["intent_id"]))]})

    packet = {
        "schema_version": SCHEMA, "status": "REPORT_READY" if closed else "NO_CLOSED_TRADES",
        "as_of": cutoff.isoformat().replace("+00:00", "Z"), "closed_trade_count": len(closed),
        "open_position_count": len(open_rows), "exit_fill_count": sum(row["exit_fill_count"] for row in closed + open_rows),
        "closed_trades": sorted(closed, key=lambda row: (row["closed_at"], row["intent_id"])),
        "open_positions": sorted(open_rows, key=lambda row: (row["instrument"], row["intent_id"])),
        "by_instrument_and_side": grouped,
        "journal_lineage": sorted(set(lineage)),
        "read_only": True, "execution_authorized": False,
        "trading_authorized": False, "broker_submission_allowed": False, "live_trading_enabled": False,
        "limitations": [
            "Native price-times-quantity units are not monetary account-currency PnL or R multiples.",
            "Metrics are grouped by instrument and side; cross-instrument results are never summed.",
            "Contract size, tick value, commission currency, financing, margin and FX conversion are not applied.",
            "Descriptive sample metrics do not establish calibrated edge or out-of-sample performance.",
        ],
    }
    packet["report_hash"] = _hash(packet)
    return packet
