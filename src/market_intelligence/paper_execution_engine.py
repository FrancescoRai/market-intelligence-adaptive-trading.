"""Deterministic OHLC paper-entry simulator; never connects to a broker.

OHLC values are treated as midpoint prices. Executable liquidity is explicit and
caller-supplied; tick volume is never converted into fill capacity. Entry fills only.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .order_intent_store import OrderIntentEventStore

SCHEMA = "paper-execution-engine/0.1.0"
_EVENT_TYPES = {"ORDER_ACCEPTED", "ENTRY_FILL", "EXIT_FILL", "NO_FILL", "EXPIRED", "REJECTED"}
_FINAL_BAR_EVENTS = {"ENTRY_FILL", "NO_FILL", "EXPIRED", "REJECTED"}


class PaperExecutionError(ValueError):
    """Invalid paper execution input or journal state."""


def _json(value: Any) -> str:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise PaperExecutionError("strict JSON payload required") from exc


def _hash(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _decimal(value: Any, name: str, *, minimum: Decimal | None = None) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise PaperExecutionError(name + " must be a finite decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise PaperExecutionError(name + " must be a finite decimal") from exc
    if not result.is_finite() or (minimum is not None and result < minimum):
        raise PaperExecutionError(name + " is outside the permitted range")
    return result


def _instant(value: Any, name: str) -> datetime:
    if not isinstance(value, str):
        raise PaperExecutionError(name + " must be a timezone-aware ISO timestamp")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PaperExecutionError(name + " is invalid") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise PaperExecutionError(name + " must include a timezone")
    return result.astimezone(timezone.utc)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _normalize_bar(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise PaperExecutionError("bar must be an object")
    required = (raw.get("instrument"), raw.get("timeframe"), raw.get("source"),
                raw.get("available_quantity_source"))
    if not all(isinstance(value, str) and value.strip() for value in required):
        raise PaperExecutionError("instrument, timeframe, source and available_quantity_source are required")
    opened = _instant(raw.get("open_time"), "open_time")
    closed = _instant(raw.get("close_time"), "close_time")
    if closed <= opened:
        raise PaperExecutionError("close_time must follow open_time")
    prices = {name: _decimal(raw.get(name), name, minimum=Decimal("0"))
              for name in ("open", "high", "low", "close")}
    if any(value <= 0 for value in prices.values()):
        raise PaperExecutionError("OHLC prices must be positive")
    if prices["high"] < max(prices.values()) or prices["low"] > min(prices.values()):
        raise PaperExecutionError("OHLC envelope is inconsistent")
    available = _decimal(raw.get("available_quantity"), "available_quantity", minimum=Decimal("0"))
    bar = {
        "instrument": raw["instrument"].strip().upper(),
        "timeframe": raw["timeframe"].strip().upper(),
        "source": raw["source"].strip(),
        "available_quantity_source": raw["available_quantity_source"].strip(),
        "open_time": _iso(opened), "close_time": _iso(closed),
        "open": str(prices["open"]), "high": str(prices["high"]),
        "low": str(prices["low"]), "close": str(prices["close"]),
        "available_quantity": str(available),
    }
    supplied_id = raw.get("bar_id")
    bar["bar_id"] = supplied_id.strip() if isinstance(supplied_id, str) and supplied_id.strip() else _hash({
        "instrument": bar["instrument"], "timeframe": bar["timeframe"],
        "open_time": bar["open_time"], "close_time": bar["close_time"],
    })
    return bar


class PaperExecutionPolicy:
    def __init__(self, *, spread: Any = "0", slippage_bps: Any = "0", commission_per_unit: Any = "0"):
        self.spread = _decimal(spread, "spread", minimum=Decimal("0"))
        self.slippage_bps = _decimal(slippage_bps, "slippage_bps", minimum=Decimal("0"))
        self.commission_per_unit = _decimal(commission_per_unit, "commission_per_unit", minimum=Decimal("0"))
        if self.slippage_bps > Decimal("10000"):
            raise PaperExecutionError("slippage_bps cannot exceed 10000")
        self.policy_hash = _hash({
            "spread": str(self.spread), "slippage_bps": str(self.slippage_bps),
            "commission_per_unit": str(self.commission_per_unit),
        })


class PaperExecutionJournal:
    """Append-only, hash-chained simulation event journal."""

    def __init__(self, path: str | Path, *, initialize: bool = True, readonly: bool = False):
        self.path = Path(path)
        self.readonly = readonly
        if initialize:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._db() as connection:
                connection.execute(
                """CREATE TABLE IF NOT EXISTS paper_execution_events(
                    event_id TEXT PRIMARY KEY, intent_id TEXT NOT NULL, version INTEGER NOT NULL,
                    bar_id TEXT NOT NULL, event_type TEXT NOT NULL, event_at TEXT NOT NULL,
                    payload TEXT NOT NULL, prev_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
                    UNIQUE(intent_id, version), UNIQUE(intent_id, bar_id, event_type))"""
                )
                connection.execute("CREATE INDEX IF NOT EXISTS idx_paper_exec_bar ON paper_execution_events(bar_id)")
                connection.execute("""CREATE TRIGGER IF NOT EXISTS paper_execution_no_update
                BEFORE UPDATE ON paper_execution_events
                BEGIN SELECT RAISE(ABORT, 'append-only paper execution journal'); END""")
                connection.execute("""CREATE TRIGGER IF NOT EXISTS paper_execution_no_delete
                BEFORE DELETE ON paper_execution_events
                BEGIN SELECT RAISE(ABORT, 'append-only paper execution journal'); END""")

    @contextmanager
    def _db(self):
        if self.readonly:
            connection = sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True, timeout=15)
            connection.execute("PRAGMA query_only=ON")
        else:
            connection = sqlite3.connect(self.path, timeout=15)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _rows(self, connection, intent_id: str):
        return connection.execute(
            """SELECT event_id,intent_id,version,bar_id,event_type,event_at,payload,prev_hash,event_hash
            FROM paper_execution_events WHERE intent_id=? ORDER BY version""", (intent_id,)
        ).fetchall()

    def _project(self, rows):
        previous = "GENESIS"
        projected = []
        last_at = None
        for row in rows:
            event_id, intent_id, version, bar_id, event_type, event_at, raw_payload, prev_hash, event_hash = row
            try:
                payload = json.loads(raw_payload)
            except (TypeError, ValueError) as exc:
                raise PaperExecutionError("stored paper execution payload is invalid JSON") from exc
            if not isinstance(payload, dict):
                raise PaperExecutionError("stored paper execution payload must be an object")
            instant = _instant(event_at, "event_at")
            body = {"event_id": event_id, "intent_id": intent_id, "version": version,
                    "bar_id": bar_id, "event_type": event_type, "event_at": event_at,
                    "payload": payload, "prev_hash": prev_hash}
            if (version != len(projected) + 1
                or event_id != f"{intent_id}-paper-{version:08d}"
                or not bar_id or event_type not in _EVENT_TYPES or prev_hash != previous
                or _hash(body) != event_hash or (last_at is not None and instant < last_at)):
                raise PaperExecutionError("paper execution event sequence, identity, timestamp or hash is invalid")
            projected.append({**body, "event_hash": event_hash})
            previous, last_at = event_hash, instant
        return projected

    def events_for(self, intent_id: str) -> list[dict[str, Any]]:
        with self._db() as connection:
            rows = self._rows(connection, intent_id)
        return self._project(rows)

    def append(self, *, intent_id: str, bar_id: str, event_type: str, event_at: str,
               payload: dict[str, Any]):
        if not isinstance(intent_id, str) or not intent_id.strip() or not isinstance(bar_id, str) or not bar_id.strip():
            raise PaperExecutionError("intent_id and bar_id are required")
        if event_type not in _EVENT_TYPES or not isinstance(payload, dict):
            raise PaperExecutionError("unsupported event type or invalid payload")
        instant = _instant(event_at, "event_at")
        _json(payload)
        with self._db() as connection:
            connection.execute("BEGIN IMMEDIATE")
            events = self._project(self._rows(connection, intent_id))
            duplicate = next((event for event in events
                              if event["bar_id"] == bar_id and event["event_type"] == event_type), None)
            if duplicate is not None:
                if duplicate["payload"] != payload:
                    raise PaperExecutionError("idempotency collision: same bar event has different content")
                return duplicate
            if events and instant < _instant(events[-1]["event_at"], "previous event_at"):
                raise PaperExecutionError("paper execution event time regression")
            version = len(events) + 1
            body = {"event_id": f"{intent_id}-paper-{version:08d}", "intent_id": intent_id,
                    "version": version, "bar_id": bar_id, "event_type": event_type,
                    "event_at": _iso(instant), "payload": payload,
                    "prev_hash": events[-1]["event_hash"] if events else "GENESIS"}
            event_hash = _hash(body)
            connection.execute("INSERT INTO paper_execution_events VALUES(?,?,?,?,?,?,?,?,?)",
                (body["event_id"], intent_id, version, bar_id, event_type, body["event_at"],
                 _json(payload), body["prev_hash"], event_hash))
        return {**body, "event_hash": event_hash}

    def events_for_bar(self, bar_id: str) -> list[dict[str, Any]]:
        with self._db() as connection:
            ids = [row[0] for row in connection.execute(
                "SELECT DISTINCT intent_id FROM paper_execution_events WHERE bar_id=? ORDER BY intent_id",
                (bar_id,)).fetchall()]
        return [event for intent_id in ids for event in self.events_for(intent_id) if event["bar_id"] == bar_id]

    def verify(self, intent_id: str) -> dict[str, Any]:
        try:
            events = self.events_for(intent_id)
            return {"intent_id": intent_id, "status": "VALID" if events else "EMPTY",
                    "event_count": len(events), "event_hash": events[-1]["event_hash"] if events else None,
                    "execution_authorized": False, "broker_submission_allowed": False}
        except PaperExecutionError as exc:
            return {"intent_id": intent_id, "status": "INVALID", "reason": str(exc),
                    "execution_authorized": False}


def _reference_fill(intent: dict[str, Any], bar: dict[str, Any]) -> tuple[Decimal | None, str]:
    side, order_type = intent.get("side"), intent.get("order_type")
    opened, high, low = Decimal(bar["open"]), Decimal(bar["high"]), Decimal(bar["low"])
    limit = _decimal(intent["limit_price"], "limit_price", minimum=Decimal("0")) if intent.get("limit_price") is not None else None
    stop = _decimal(intent["stop_price"], "stop_price", minimum=Decimal("0")) if intent.get("stop_price") is not None else None
    if order_type == "MARKET_REVIEW":
        return opened, "MARKET_AT_BAR_OPEN"
    if order_type == "LIMIT_REVIEW":
        if limit is None:
            return None, "LIMIT_PRICE_MISSING"
        if side == "BUY":
            if opened <= limit: return opened, "LIMIT_GAP"
            if low <= limit: return limit, "LIMIT_TOUCH"
        else:
            if opened >= limit: return opened, "LIMIT_GAP"
            if high >= limit: return limit, "LIMIT_TOUCH"
        return None, "LIMIT_NOT_TOUCHED"
    if order_type == "STOP_REVIEW":
        if stop is None: return None, "STOP_TRIGGER_MISSING"
        if side == "BUY":
            if opened >= stop: return opened, "STOP_GAP"
            if high >= stop: return stop, "STOP_TRIGGERED"
        else:
            if opened <= stop: return opened, "STOP_GAP"
            if low <= stop: return stop, "STOP_TRIGGERED"
        return None, "STOP_NOT_TRIGGERED"
    if order_type == "STOP_LIMIT_REVIEW":
        if stop is None or limit is None: return None, "STOP_LIMIT_TRIGGER_OR_LIMIT_MISSING"
        if side == "BUY":
            if limit < stop: return None, "STOP_LIMIT_RELATION_INVALID"
            if stop <= opened <= limit: return opened, "STOP_LIMIT_GAP"
            if opened > limit: return None, "STOP_LIMIT_GAP_MISSED"
            if high >= stop and low <= limit: return None, "STOP_LIMIT_INTRABAR_PATH_UNKNOWN"
        else:
            if limit > stop: return None, "STOP_LIMIT_RELATION_INVALID"
            if limit <= opened <= stop: return opened, "STOP_LIMIT_GAP"
            if opened < limit: return None, "STOP_LIMIT_GAP_MISSED"
            if low <= stop and high >= limit: return None, "STOP_LIMIT_INTRABAR_PATH_UNKNOWN"
        return None, "STOP_LIMIT_NOT_TRIGGERED"
    return None, "UNSUPPORTED_ORDER_TYPE"


def _price_and_costs(reference: Decimal, *, side: str, quantity: Decimal,
                     policy: PaperExecutionPolicy, limit_price: Decimal | None = None) -> dict[str, str]:
    half_spread = policy.spread / Decimal("2")
    slippage = reference * policy.slippage_bps / Decimal("10000")
    direction = Decimal("1") if side == "BUY" else Decimal("-1")
    proposed = reference + direction * (half_spread + slippage)
    if limit_price is not None:
        proposed = min(proposed, limit_price) if side == "BUY" else max(proposed, limit_price)
    if proposed <= 0:
        raise PaperExecutionError("simulated execution price is not positive")
    adverse = max(Decimal("0"), (proposed - reference) * direction)
    spread_cost = min(half_spread, adverse) * quantity
    slippage_cost = max(Decimal("0"), adverse - half_spread) * quantity
    commission = policy.commission_per_unit * quantity
    return {"reference_price": str(reference), "execution_price": str(proposed),
            "spread_cost": str(spread_cost), "slippage_cost": str(slippage_cost),
            "commission": str(commission), "quantity": str(quantity)}


class PaperExecutionEngine:
    """Simulate queued offline order intents against closed, provenance-tagged bars."""

    def __init__(self, *, order_store: OrderIntentEventStore, journal_path: str | Path,
                 policy: PaperExecutionPolicy | None = None):
        if not isinstance(order_store, OrderIntentEventStore):
            raise PaperExecutionError("OrderIntentEventStore required")
        self.order_store = order_store
        self.journal = PaperExecutionJournal(journal_path)
        self.policy = policy or PaperExecutionPolicy()

    def _process_protective_exits(self, bar: dict[str, Any], fingerprint: str) -> tuple[list[dict[str, Any]], Decimal]:
        """Close paper positions against a later bar; ambiguous dual touches fail closed."""
        projection = self.order_store.reconcile(as_of=bar["open_time"], instrument=bar["instrument"])
        opened, high, low = (Decimal(bar[key]) for key in ("open", "high", "low"))
        capacity = Decimal(bar["available_quantity"])
        results: list[dict[str, Any]] = []
        for item in projection.get("intents", []):
            if item.get("status") not in {"PAPER_PARTIAL", "PAPER_FILLED"}:
                continue
            intent_id, intent = item["intent_id"], item["snapshot"]
            events = self.journal.events_for(intent_id)
            accepted = [e for e in events if e["event_type"] == "ORDER_ACCEPTED"]
            if (len(accepted) != 1 or accepted[0]["payload"].get("instrument") != bar["instrument"]
                    or accepted[0]["payload"].get("model_version") != SCHEMA
                    or accepted[0]["payload"].get("policy_hash") != self.policy.policy_hash):
                raise PaperExecutionError("protective exit lacks matching durable acceptance and cost policy")
            for existing in events:
                if existing["bar_id"] == bar["bar_id"] and existing["payload"].get("bar_fingerprint") != fingerprint:
                    raise PaperExecutionError("bar_id reused with different OHLC/liquidity content")
            recovered_exit = next((e for e in events if e["bar_id"] == bar["bar_id"] and e["event_type"] == "EXIT_FILL"), None)
            if recovered_exit is not None:
                entry_total = sum((_decimal(e["payload"].get("quantity"), "entry quantity", minimum=Decimal("0"))
                                   for e in events if e["event_type"] == "ENTRY_FILL"), Decimal("0"))
                exit_total = sum((_decimal(e["payload"].get("quantity"), "exit quantity", minimum=Decimal("0"))
                                  for e in events if e["event_type"] == "EXIT_FILL"), Decimal("0"))
                current = self.order_store.get(intent_id)
                if (entry_total > 0 and entry_total == exit_total and current is not None
                        and current["status"] == "PAPER_FILLED"
                        and not any(_instant(e["event_at"], "order lifecycle event") > _instant(bar["close_time"], "bar close")
                                    for e in current["events"])):
                    self.order_store.transition(intent_id, to_status="PAPER_CLOSED", at=recovered_exit["event_at"],
                        reason="Recovered durable protective exit after interrupted lifecycle update",
                        expected_version=current["version"],
                        reference={"recovered_from_journal": True, "exit_event_id": recovered_exit["event_id"]})
                elif (entry_total > 0 and entry_total == exit_total and current is not None
                        and current["status"] == "PAPER_PARTIAL"
                        and not any(_instant(e["event_at"], "order lifecycle event") > _instant(bar["close_time"], "bar close")
                                    for e in current["events"])):
                    requested = _decimal(current["snapshot"].get("quantity"), "intent quantity", minimum=Decimal("0"))
                    self.order_store.transition(intent_id, to_status="CANCELLED", at=recovered_exit["event_at"],
                        reason="Recovered protective exit; cancelled the unfilled residual",
                        expected_version=current["version"], reference={
                            "recovered_from_journal": True, "exit_event_id": recovered_exit["event_id"],
                            "cancelled_unfilled_quantity": str(max(Decimal("0"), requested - entry_total)),
                        })
                continue
            entries = [e for e in events if e["event_type"] == "ENTRY_FILL"
                       and _instant(e["event_at"], "entry event time") <= _instant(bar["open_time"], "bar open")]
            exits = [e for e in events if e["event_type"] == "EXIT_FILL"
                     and _instant(e["event_at"], "exit event time") <= _instant(bar["open_time"], "bar open")]
            entry_quantity = sum((_decimal(e["payload"]["quantity"], "entry quantity", minimum=Decimal("0")) for e in entries), Decimal("0"))
            exit_quantity = sum((_decimal(e["payload"]["quantity"], "exit quantity", minimum=Decimal("0")) for e in exits), Decimal("0"))
            remaining = entry_quantity - exit_quantity
            if remaining <= 0 or not entries:
                continue
            metadata = intent.get("metadata") if isinstance(intent.get("metadata"), dict) else {}
            protective_stop = metadata.get("protective_stop_price")
            stop = _decimal(protective_stop, "protective stop", minimum=Decimal("0")) if protective_stop is not None else None
            target = _decimal(intent["target_price"], "protective target", minimum=Decimal("0")) if intent.get("target_price") is not None else None
            side = intent["side"]
            average_entry = sum((_decimal(e["payload"]["execution_price"], "entry execution", minimum=Decimal("0")) *
                                 _decimal(e["payload"]["quantity"], "entry quantity", minimum=Decimal("0")) for e in entries), Decimal("0")) / entry_quantity
            if ((stop is not None and ((side == "BUY" and stop >= average_entry) or (side == "SELL" and stop <= average_entry)))
                    or (target is not None and ((side == "BUY" and target <= average_entry) or (side == "SELL" and target >= average_entry)))):
                raise PaperExecutionError("protective stop or target is not on the protective side of the entry")
            stop_hit = target_hit = False
            reason = None
            if side == "BUY":
                if stop is not None and opened <= stop: stop_hit, reason = True, "STOP_GAP"
                elif target is not None and opened >= target: target_hit, reason = True, "TARGET_GAP"
                else:
                    stop_hit = stop is not None and low <= stop
                    target_hit = target is not None and high >= target
            elif side == "SELL":
                if stop is not None and opened >= stop: stop_hit, reason = True, "STOP_GAP"
                elif target is not None and opened <= target: target_hit, reason = True, "TARGET_GAP"
                else:
                    stop_hit = stop is not None and high >= stop
                    target_hit = target is not None and low <= target
            if stop_hit and target_hit:
                results.append({"intent_id": intent_id, "status": "DEFERRED", "reason": "STOP_TARGET_INTRABAR_PATH_UNKNOWN"})
                continue
            if not stop_hit and not target_hit:
                continue
            if stop_hit:
                reference = opened if reason == "STOP_GAP" else stop
                reason = reason or "STOP_TOUCHED"
            else:
                reference = opened if reason == "TARGET_GAP" else target
                reason = reason or "TARGET_TOUCHED"
            quantity = min(remaining, capacity)
            if quantity <= 0:
                results.append({"intent_id": intent_id, "status": "DEFERRED", "reason": "BAR_LIQUIDITY_CAPACITY_EXHAUSTED"})
                continue
            exit_side = "SELL" if side == "BUY" else "BUY"
            costs = _price_and_costs(reference, side=exit_side, quantity=quantity, policy=self.policy)
            avg_entry = average_entry
            entry_costs = sum((sum((_decimal(e["payload"].get(k, "0"), "entry cost", minimum=Decimal("0")) for k in ("spread_cost", "slippage_cost", "commission"))) *
                                   _decimal(e["payload"]["quantity"], "entry quantity", minimum=Decimal("0")) / entry_quantity for e in entries), Decimal("0"))
            gross = (Decimal(costs["execution_price"]) - avg_entry) * (Decimal("1") if side == "BUY" else Decimal("-1")) * quantity
            exit_cost = sum((_decimal(costs[k], "exit cost", minimum=Decimal("0")) for k in ("spread_cost", "slippage_cost", "commission")), Decimal("0"))
            allocated_entry_cost = entry_costs * quantity / entry_quantity
            payload = {"bar_fingerprint": fingerprint, "instrument": bar["instrument"], "side": side,
                       "reason": reason, "stop_price": str(stop) if stop is not None else None,
                       "target_price": str(target) if target is not None else None,
                       "policy_hash": self.policy.policy_hash, "liquidity_source": bar["available_quantity_source"],
                       **costs, "quantity": str(quantity), "remaining_position_quantity": str(remaining - quantity),
                       "average_entry_price": str(avg_entry), "gross_pnl": str(gross),
                       "allocated_entry_cost": str(allocated_entry_cost), "exit_cost": str(exit_cost),
                       "net_realized_pnl": str(gross - allocated_entry_cost - exit_cost)}
            self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="EXIT_FILL",
                                event_at=bar["close_time"], payload=payload)
            capacity -= quantity
            if remaining == quantity and item["status"] == "PAPER_FILLED":
                self.order_store.transition(intent_id, to_status="PAPER_CLOSED", at=bar["close_time"],
                    reason="Paper position fully closed by protective exit", expected_version=item["version"],
                    reference={"exit_event_id": intent_id + "-paper-" + str(len(events) + 1).zfill(8), "reason": reason})
            elif remaining == quantity and item["status"] == "PAPER_PARTIAL":
                requested = _decimal(intent.get("quantity"), "intent quantity", minimum=Decimal("0"))
                self.order_store.transition(intent_id, to_status="CANCELLED", at=bar["close_time"],
                    reason="Protective exit closed the filled position; unfilled residual cancelled",
                    expected_version=item["version"], reference={
                        "exit_event_id": intent_id + "-paper-" + str(len(events) + 1).zfill(8),
                        "reason": reason, "cancelled_unfilled_quantity": str(max(Decimal("0"), requested - entry_quantity)),
                    })
            results.append({"intent_id": intent_id, **payload, "status": "PAPER_CLOSED" if remaining == quantity else "POSITION_OPEN"})
        return results, Decimal(bar["available_quantity"]) - capacity

    def process_bar(self, raw_bar: dict[str, Any]) -> dict[str, Any]:
        bar = _normalize_bar(raw_bar)
        opened, closed = _instant(bar["open_time"], "open_time"), _instant(bar["close_time"], "close_time")
        fingerprint = _hash({key: value for key, value in bar.items() if key != "bar_id"})
        for event in self.journal.events_for_bar(bar["bar_id"]):
            if event["payload"].get("bar_fingerprint") != fingerprint:
                raise PaperExecutionError("bar_id reused with different OHLC/liquidity content")
        exit_rows, exit_quantity = self._process_protective_exits(bar, fingerprint)
        # Project the queue at bar OPEN; orders queued later cannot use earlier high/low.
        projection = self.order_store.reconcile(as_of=bar["open_time"], instrument=bar["instrument"])
        closed_or_reviewed_exit_ids = {row["intent_id"] for row in exit_rows}
        closed_or_reviewed_exit_ids.update(
            event["intent_id"] for event in self.journal.events_for_bar(bar["bar_id"])
            if event["event_type"] == "EXIT_FILL"
        )
        intents = sorted(
            [row for row in projection["intents"]
             if row["status"] in {"PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL"}
             and row["intent_id"] not in closed_or_reviewed_exit_ids],
            key=lambda row: (row["snapshot"].get("created_at", ""), row["intent_id"]),
        )
        bar_events = self.journal.events_for_bar(bar["bar_id"])
        for event in bar_events:
            if event["payload"].get("bar_fingerprint") != fingerprint:
                raise PaperExecutionError("bar_id reused with different OHLC/liquidity content")
        used = sum((_decimal(event["payload"].get("quantity"), "journal fill quantity", minimum=Decimal("0"))
                    for event in bar_events if event["event_type"] in {"ENTRY_FILL", "EXIT_FILL"}), Decimal("0"))
        available = Decimal(bar["available_quantity"])
        if used > available:
            raise PaperExecutionError("existing journal fills exceed the bar's explicit liquidity capacity")
        capacity = available - used
        accepted = expired = rejected = skipped = 0
        fill_rows, outcomes = [], []
        closed_at = bar["close_time"]

        for item in intents:
            intent_id, intent, status = item["intent_id"], item["snapshot"], item["status"]
            if status not in {"PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL"}:
                continue
            events = self.journal.events_for(intent_id)
            accepted_event = next((event for event in events if event["event_type"] == "ORDER_ACCEPTED"), None)
            if accepted_event is not None:
                acceptance_payload = accepted_event["payload"]
                if (acceptance_payload.get("instrument") != bar["instrument"]
                        or acceptance_payload.get("model_version") != SCHEMA
                        or acceptance_payload.get("policy_hash") != self.policy.policy_hash):
                    raise PaperExecutionError(
                        "durable paper acceptance conflicts with current instrument, model or cost policy"
                    )
            same_bar = [event for event in events if event["bar_id"] == bar["bar_id"]]
            if any(event["event_type"] in _FINAL_BAR_EVENTS for event in same_bar):
                latest = self.order_store.get(intent_id)
                if latest is not None and (not latest["events"] or _instant(latest["events"][-1]["event_at"], "latest order event") <= closed):
                    final_type = next(event["event_type"] for event in reversed(same_bar) if event["event_type"] in _FINAL_BAR_EVENTS)
                    if final_type == "EXPIRED":
                        target_status = "EXPIRED"
                    elif final_type == "REJECTED":
                        target_status = "REJECTED"
                    elif final_type == "ENTRY_FILL":
                        prior_fills = sum((_decimal(event["payload"].get("quantity"), "journal fill quantity", minimum=Decimal("0"))
                                           for event in events if event["event_type"] == "ENTRY_FILL"), Decimal("0"))
                        requested = _decimal(intent.get("quantity"), "intent quantity", minimum=Decimal("0"))
                        target_status = "PAPER_FILLED" if prior_fills >= requested else "PAPER_PARTIAL"
                    else:
                        target_status = "PAPER_OPEN"
                    current_status = latest["status"]
                    current_version = latest["version"]
                    if current_status == "PAPER_QUEUED" and target_status in {"PAPER_OPEN", "PAPER_PARTIAL", "PAPER_FILLED"}:
                        latest = self.order_store.transition(intent_id, to_status="PAPER_OPEN", at=closed_at,
                            reason="Recovered paper acceptance from durable execution journal", expected_version=current_version,
                            reference={"recovered_from_journal": True, "bar_id": bar["bar_id"]})
                        current_status, current_version = latest["status"], latest["version"]
                    if target_status in {"EXPIRED", "REJECTED"} and current_status in {"PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL"}:
                        self.order_store.transition(intent_id, to_status=target_status, at=closed_at,
                            reason="Recovered terminal paper state from durable execution journal", expected_version=current_version,
                            reference={"recovered_from_journal": True, "bar_id": bar["bar_id"]})
                    elif target_status in {"PAPER_PARTIAL", "PAPER_FILLED"}:
                        if current_status == "PAPER_OPEN" or (current_status == "PAPER_PARTIAL" and target_status == "PAPER_FILLED"):
                            self.order_store.transition(intent_id, to_status=target_status, at=closed_at,
                                reason="Recovered paper fill state from durable execution journal", expected_version=current_version,
                                reference={"recovered_from_journal": True, "bar_id": bar["bar_id"]})
                skipped += 1
                continue
            if any(event["payload"].get("bar_fingerprint") != fingerprint for event in same_bar):
                raise PaperExecutionError("bar_id reused with different content for intent")
            if not any(event["event_type"] in _FINAL_BAR_EVENTS for event in same_bar):
                if any(_instant(event["event_at"], "journal event time") > closed for event in events):
                    raise PaperExecutionError("non-chronological bar replay would cross future execution events")
            filled_before = sum((_decimal(event["payload"].get("quantity"), "journal fill quantity", minimum=Decimal("0"))
                                 for event in events if event["event_type"] == "ENTRY_FILL"), Decimal("0"))
            total = _decimal(intent.get("quantity"), "intent quantity", minimum=Decimal("0"))
            remaining = total - filled_before
            if remaining <= 0:
                raise PaperExecutionError("order lifecycle and paper fill journal quantity disagree")
            expiry = intent.get("expiry")
            if expiry and _instant(expiry, "intent expiry") <= closed:
                payload = {"bar_fingerprint": fingerprint, "reason": "EXPIRY_AT_OR_BEFORE_BAR_CLOSE",
                           "remaining_quantity": str(remaining)}
                self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="EXPIRED",
                                    event_at=closed_at, payload=payload)
                self.order_store.transition(intent_id, to_status="EXPIRED", at=closed_at,
                    reason="Paper simulation expiry resolved conservatively at bar close",
                    expected_version=item["version"], reference=payload)
                expired += 1
                outcomes.append({"intent_id": intent_id, "status": "EXPIRED", "reason": payload["reason"]})
                continue

            current = item
            if status == "PAPER_QUEUED":
                accept_payload = accepted_event["payload"] if accepted_event is not None else {
                    "bar_fingerprint": fingerprint, "instrument": bar["instrument"],
                    "model_version": SCHEMA, "policy_hash": self.policy.policy_hash,
                    "liquidity_source": bar["available_quantity_source"]}
                if accepted_event is None:
                    self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="ORDER_ACCEPTED",
                                        event_at=closed_at, payload=accept_payload)
                # Reconcile the cross-store boundary after the durable journal write:
                # a retry may find either QUEUED (transition not committed) or OPEN
                # (transition committed before a process interruption).
                latest = self.order_store.get(intent_id)
                if latest is None:
                    raise PaperExecutionError("accepted order disappeared from lifecycle store")
                if latest["events"] and _instant(latest["events"][-1]["event_at"], "latest order event") > closed:
                    raise PaperExecutionError("cannot recover an acceptance across a future order lifecycle event")
                acceptance_at = accepted_event["event_at"] if accepted_event is not None else closed_at
                if latest["status"] == "PAPER_QUEUED":
                    current = self.order_store.transition(intent_id, to_status="PAPER_OPEN", at=acceptance_at,
                        reason="Accepted by deterministic local paper simulator",
                        expected_version=latest["version"], reference=accept_payload)
                elif latest["status"] in {"PAPER_OPEN", "PAPER_PARTIAL"}:
                    current = latest
                else:
                    raise PaperExecutionError("order lifecycle conflicts with durable paper acceptance")
                accepted += 1
            elif accepted_event is None and not events:
                accept_payload = {"bar_fingerprint": fingerprint, "instrument": bar["instrument"],
                                  "model_version": SCHEMA, "policy_hash": self.policy.policy_hash,
                                  "liquidity_source": bar["available_quantity_source"]}
                self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="ORDER_ACCEPTED",
                                    event_at=closed_at, payload=accept_payload)
                accepted += 1

            reference, fill_kind = _reference_fill(intent, bar)
            if fill_kind in {"STOP_TRIGGER_MISSING", "STOP_LIMIT_TRIGGER_OR_LIMIT_MISSING",
                             "STOP_LIMIT_RELATION_INVALID", "UNSUPPORTED_ORDER_TYPE"}:
                rejection = {"bar_fingerprint": fingerprint, "reason": fill_kind}
                self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="REJECTED",
                                    event_at=closed_at, payload=rejection)
                self.order_store.transition(intent_id, to_status="REJECTED", at=closed_at,
                    reason="Paper simulator rejected an invalid order instruction",
                    expected_version=current["version"], reference=rejection)
                rejected += 1
                outcomes.append({"intent_id": intent_id, "status": "REJECTED", "reason": fill_kind})
                continue

            if reference is None:
                no_fill_reason = fill_kind
            elif capacity <= 0:
                no_fill_reason = "BAR_LIQUIDITY_CAPACITY_EXHAUSTED"
            else:
                fill_quantity = min(remaining, capacity)
                limit_price = (_decimal(intent["limit_price"], "limit_price", minimum=Decimal("0"))
                               if intent.get("limit_price") is not None
                               and intent.get("order_type") in {"LIMIT_REVIEW", "STOP_LIMIT_REVIEW"} else None)
                costs = _price_and_costs(reference, side=intent["side"], quantity=fill_quantity,
                                         policy=self.policy, limit_price=limit_price)
                payload = {"bar_fingerprint": fingerprint, "fill_kind": fill_kind,
                           "liquidity_source": bar["available_quantity_source"],
                           "policy_hash": self.policy.policy_hash, **costs,
                           "remaining_quantity_after_fill": str(remaining - fill_quantity),
                           "instrument": bar["instrument"], "side": intent["side"]}
                # Persist fill first so recovery cannot generate a duplicate execution.
                self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="ENTRY_FILL",
                                    event_at=closed_at, payload=payload)
                capacity -= fill_quantity
                target = "PAPER_FILLED" if remaining - fill_quantity == 0 else "PAPER_PARTIAL"
                if current["status"] == "PAPER_OPEN" and target in {"PAPER_PARTIAL", "PAPER_FILLED"}:
                    current = self.order_store.transition(intent_id, to_status=target, at=closed_at,
                        reason="Deterministic paper entry fill recorded",
                        expected_version=current["version"], reference=payload)
                elif current["status"] == "PAPER_PARTIAL" and target == "PAPER_FILLED":
                    current = self.order_store.transition(intent_id, to_status="PAPER_FILLED", at=closed_at,
                        reason="Remaining paper entry quantity filled",
                        expected_version=current["version"], reference=payload)
                fill_rows.append({"intent_id": intent_id, **payload, "status": target})
                outcomes.append({"intent_id": intent_id, "status": target, "fill_kind": fill_kind})
                continue

            no_fill = {"bar_fingerprint": fingerprint, "reason": no_fill_reason,
                       "remaining_quantity": str(remaining), "policy_hash": self.policy.policy_hash}
            self.journal.append(intent_id=intent_id, bar_id=bar["bar_id"], event_type="NO_FILL",
                                event_at=closed_at, payload=no_fill)
            outcomes.append({"intent_id": intent_id, "status": current["status"], "reason": no_fill_reason})

        used_total = Decimal(bar["available_quantity"]) - capacity
        return {
            "schema_version": SCHEMA, "status": "PROCESSED" if outcomes or exit_rows else "NO_ELIGIBLE_ORDERS",
            "instrument": bar["instrument"], "timeframe": bar["timeframe"], "bar_id": bar["bar_id"],
            "open_time": bar["open_time"], "close_time": bar["close_time"],
            "queue_as_of": bar["open_time"], "eligible_order_count": len(intents),
            "accepted_count": accepted, "fill_count": len(fill_rows), "exit_fill_count": sum(1 for item in exit_rows if item.get("execution_price") is not None), "expired_count": expired,
            "rejected_count": rejected, "idempotent_skip_count": skipped,
            "available_quantity": bar["available_quantity"], "filled_quantity": str(used_total),
            "remaining_quantity_capacity": str(capacity), "fills": fill_rows, "exit_fills": exit_rows, "outcomes": outcomes,
            "policy_hash": self.policy.policy_hash, "journal_status": "APPEND_ONLY_HASH_CHAIN",
            "execution_authorized": False, "broker_submission_allowed": False, "live_trading_enabled": False,
            "limitations": [
                "Deterministic research simulation, not broker or exchange execution.",
                "OHLC prices are treated as midpoint prices; spread is a fixed price-unit input.",
                "Available quantity must be explicit and is not inferred from tick volume.",
                "OHLC cannot reveal intrabar path; ambiguous stop-limit fills are not simulated.",
                "Protective stop/target exits are simulated only when explicit stop-loss metadata or target_price exists; ambiguous dual touches are deferred.",
                "Realized PnL is recorded in quote-price units; contract multipliers, account-currency conversion and margin are not applied here.",
                "No sizing, risk approval or broker submission is performed.",
            ],
        }
