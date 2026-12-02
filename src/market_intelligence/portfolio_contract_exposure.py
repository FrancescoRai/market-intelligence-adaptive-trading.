"""Contract- and currency-normalized portfolio exposure for shadow/paper review.

Only explicit instrument contract models are accepted. Pending paper intent
quantity is reduced by hash-verified fills from the paper execution journal;
the filled quantity is counted once as an open paper position. No broker
execution, margin, stop-risk or portfolio VaR is calculated here.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Mapping

from .currency_exposure_contract import FxConversionSnapshot, convert_currency_exposure
from .order_intent_store import OrderIntentEventStore
from .paper_execution_engine import PaperExecutionJournal


SCHEMA = "portfolio-contract-exposure/0.1.0"
_PAPER_ACTIVE = {"PAPER_QUEUED", "PAPER_OPEN", "PAPER_PARTIAL"}
_PAPER_FILL_STATES = {"PAPER_PARTIAL", "PAPER_FILLED", "CANCELLED", "EXPIRED"}


class PortfolioContractExposureError(ValueError):
    """Invalid or inconsistent portfolio contract exposure input."""


def _instant(value: Any, label: str) -> datetime:
    if not isinstance(value, str):
        raise PortfolioContractExposureError(label + " must be a timezone-aware ISO timestamp")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PortfolioContractExposureError(label + " is invalid") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise PortfolioContractExposureError(label + " must include timezone")
    return result.astimezone(timezone.utc)


def _decimal(value: Any, label: str, *, positive: bool = False, nonnegative: bool = False) -> Decimal:
    if value is None or isinstance(value, bool):
        raise PortfolioContractExposureError(label + " must be a finite decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise PortfolioContractExposureError(label + " must be a finite decimal") from exc
    if not result.is_finite() or (positive and result <= 0) or (nonnegative and result < 0):
        raise PortfolioContractExposureError(label + " is outside the permitted range")
    return result


def _hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                         allow_nan=False, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _normalize_specs(specs: Mapping[str, Any], *, cutoff: datetime, max_age_seconds: int):
    normalized = {}
    lineage = []
    issues = []
    if not isinstance(specs, Mapping):
        return {}, ["INSTRUMENT_CONTRACT_SPECS_INVALID"], []
    for raw_symbol, raw in specs.items():
        symbol = raw_symbol.strip().upper() if isinstance(raw_symbol, str) else ""
        if not symbol or not isinstance(raw, dict):
            issues.append("INSTRUMENT_CONTRACT_SPEC_INVALID")
            continue
        if symbol in normalized:
            issues.append("INSTRUMENT_CONTRACT_SPEC_DUPLICATE_SYMBOL:" + symbol)
            continue
        try:
            mode = raw.get("calculation_mode")
            size = _decimal(raw.get("contract_size"), symbol + ".contract_size", positive=True)
            observed = _instant(raw.get("observed_at"), symbol + ".spec.observed_at")
            age = (cutoff - observed).total_seconds()
            source = raw.get("source")
            snapshot_id = raw.get("snapshot_id")
            if age < 0 or age > max_age_seconds:
                issues.append("INSTRUMENT_CONTRACT_SPEC_STALE_OR_FUTURE:" + symbol)
            if not isinstance(source, str) or not source.strip() or not isinstance(snapshot_id, str) or not snapshot_id.strip():
                issues.append("INSTRUMENT_CONTRACT_SPEC_PROVENANCE_MISSING:" + symbol)
            if raw.get("quality_status") != "VALID" or raw.get("freshness_status") != "FRESH":
                issues.append("INSTRUMENT_CONTRACT_SPEC_NOT_VALID_AND_FRESH:" + symbol)
            if mode == "FOREX":
                base = str(raw.get("base_currency") or "").strip().upper()
                quote = str(raw.get("quote_currency") or "").strip().upper()
                if (not re.fullmatch(r"[A-Z]{3}", base) or not re.fullmatch(r"[A-Z]{3}", quote)
                        or base == quote):
                    raise PortfolioContractExposureError("invalid FOREX base/quote currencies")
            elif mode == "LINEAR_CFD":
                base = None
                quote = str(raw.get("quote_currency") or "").strip().upper()
                if not re.fullmatch(r"[A-Z]{3}", quote):
                    raise PortfolioContractExposureError("LINEAR_CFD quote_currency required")
            else:
                raise PortfolioContractExposureError("unsupported calculation_mode")
            normalized[symbol] = {
                "calculation_mode": mode, "base_currency": base, "quote_currency": quote,
                "contract_size": size, "source": source, "snapshot_id": snapshot_id,
                "observed_at": observed,
            }
            if snapshot_id:
                lineage.append(snapshot_id)
        except (PortfolioContractExposureError, TypeError, ValueError):
            issues.append("INSTRUMENT_CONTRACT_SPEC_INVALID:" + symbol)
    return normalized, sorted(set(issues)), sorted(set(lineage))


def _normalize_marks(marks: Mapping[str, Any], *, cutoff: datetime, max_age_seconds: int):
    normalized = {}
    issues = []
    lineage = []
    if not isinstance(marks, Mapping):
        return {}, ["MARKS_MAP_INVALID"], []
    for raw_symbol, raw in marks.items():
        symbol = raw_symbol.strip().upper() if isinstance(raw_symbol, str) else ""
        if not symbol or not isinstance(raw, dict):
            issues.append("MARKET_MARK_INVALID")
            continue
        if symbol in normalized:
            issues.append("MARKET_MARK_DUPLICATE_SYMBOL:" + symbol)
            continue
        try:
            price = _decimal(raw.get("price"), symbol + ".mark.price", positive=True)
            observed = _instant(raw.get("observed_at"), symbol + ".mark.observed_at")
            age = (cutoff - observed).total_seconds()
            source = raw.get("source")
            snapshot_id = raw.get("snapshot_id")
            if age < 0 or age > max_age_seconds:
                issues.append("MARKET_MARK_STALE_OR_FUTURE:" + symbol)
            if not isinstance(source, str) or not source.strip() or not isinstance(snapshot_id, str) or not snapshot_id.strip():
                issues.append("MARKET_MARK_PROVENANCE_MISSING:" + symbol)
            if raw.get("quality_status") != "VALID" or raw.get("freshness_status") != "FRESH":
                issues.append("MARKET_MARK_NOT_VALID_AND_FRESH:" + symbol)
            normalized[symbol] = {"price": price, "observed_at": observed,
                                  "source": source, "snapshot_id": snapshot_id}
            if snapshot_id:
                lineage.append(snapshot_id)
        except (PortfolioContractExposureError, TypeError, ValueError):
            issues.append("MARKET_MARK_INVALID:" + symbol)
    return normalized, sorted(set(issues)), sorted(set(lineage))


def _components(spec: dict, *, side: str, quantity: Decimal, price: Decimal) -> dict[str, Decimal]:
    direction = Decimal("1") if side in {"LONG", "BUY"} else Decimal("-1")
    signed_contracts = quantity * spec["contract_size"] * direction
    if spec["calculation_mode"] == "FOREX":
        return {
            spec["base_currency"]: signed_contracts,
            spec["quote_currency"]: -(signed_contracts * price),
        }
    if spec["calculation_mode"] == "LINEAR_CFD":
        return {spec["quote_currency"]: signed_contracts * price}
    raise PortfolioContractExposureError("unsupported calculation model")


def _add(target: dict[str, Decimal], gross: dict[str, Decimal], components: Mapping[str, Decimal]):
    for currency, amount in components.items():
        target[currency] = target.get(currency, Decimal("0")) + amount
        gross[currency] = gross.get(currency, Decimal("0")) + abs(amount)


def _to_fx_result(native, account_currency, fx_snapshots, cutoff, max_age_seconds):
    return convert_currency_exposure(
        native, account_currency, tuple(fx_snapshots), cutoff.isoformat(),
        max_age_seconds=max_age_seconds,
    )


def build_portfolio_contract_exposure(
    *,
    as_of: str,
    account_currency: str,
    instrument_specs: Mapping[str, Any],
    marks: Mapping[str, Any],
    open_positions: list[dict[str, Any]] | None = None,
    open_positions_snapshot: dict[str, Any] | None = None,
    open_positions_verified_absent: bool = False,
    order_intent_store_path: str | Path | None = None,
    paper_execution_journal_path: str | Path | None = None,
    pending_orders_verified_absent: bool = False,
    broker_pending_orders_snapshot: dict[str, Any] | None = None,
    broker_pending_orders_verified_absent: bool = False,
    fx_snapshots: list[dict[str, Any]] | tuple[FxConversionSnapshot, ...] = (),
    max_market_data_age_seconds: int = 120,
    max_fx_age_seconds: int = 300,
) -> dict[str, Any]:
    """Build native-currency open, pending and combined exposure at one cutoff.

    FOREX: signed base units and the opposing quote-currency value.
    LINEAR_CFD: signed quote-currency notional (quantity * contract size * mark).
    Paper ENTRY_FILL amounts become open paper positions; only unfilled residual
    quantities in PAPER_QUEUED/PAPER_OPEN/PAPER_PARTIAL remain pending exposure.
    """
    cutoff = _instant(as_of, "as_of")
    if not isinstance(account_currency, str) or not re.fullmatch(r"[A-Za-z]{3}", account_currency.strip()):
        raise PortfolioContractExposureError("account_currency must be a three-letter currency code")
    if (isinstance(max_market_data_age_seconds, bool) or not isinstance(max_market_data_age_seconds, int)
            or max_market_data_age_seconds < 0):
        raise PortfolioContractExposureError("max_market_data_age_seconds invalid")
    if (isinstance(max_fx_age_seconds, bool) or not isinstance(max_fx_age_seconds, int)
            or max_fx_age_seconds < 0):
        raise PortfolioContractExposureError("max_fx_age_seconds invalid")
    account = account_currency.strip().upper()

    specs, issues, spec_lineage = _normalize_specs(
        instrument_specs, cutoff=cutoff, max_age_seconds=max_market_data_age_seconds)
    normalized_marks, mark_issues, mark_lineage = _normalize_marks(
        marks, cutoff=cutoff, max_age_seconds=max_market_data_age_seconds)
    issues.extend(mark_issues)

    open_net: dict[str, Decimal] = {}
    open_gross: dict[str, Decimal] = {}
    pending_net: dict[str, Decimal] = {}
    pending_gross: dict[str, Decimal] = {}
    records = []
    seen_positions = set()
    raw_positions = open_positions or []
    position_snapshot_id = None
    position_state_source = "NOT_PROVIDED"
    if not isinstance(raw_positions, list):
        issues.append("OPEN_POSITIONS_NOT_ARRAY")
        raw_positions = []
    if open_positions_snapshot is not None:
        try:
            snapshot = open_positions_snapshot
            if raw_positions:
                raise PortfolioContractExposureError("do not mix raw positions and snapshot positions")
            if (not isinstance(snapshot, dict) or snapshot.get("status") != "VALID"
                    or snapshot.get("quality_status") != "VALID"
                    or snapshot.get("freshness_status") != "FRESH"
                    or snapshot.get("query_status") != "SUCCESS"
                    or snapshot.get("coverage") != "COMPLETE"
                    or snapshot.get("complete") is not True):
                raise PortfolioContractExposureError("open position snapshot is not complete and valid")
            observed_snapshot = _instant(snapshot.get("observed_at"), "open position snapshot observed_at")
            snapshot_age = (cutoff - observed_snapshot).total_seconds()
            if snapshot_age < 0 or snapshot_age > max_market_data_age_seconds:
                raise PortfolioContractExposureError("open position snapshot stale or after cutoff")
            if not isinstance(snapshot.get("source"), str) or not snapshot["source"].strip():
                raise PortfolioContractExposureError("open position snapshot source missing")
            position_snapshot_id = snapshot.get("snapshot_id")
            if not isinstance(position_snapshot_id, str) or not position_snapshot_id.strip():
                raise PortfolioContractExposureError("open position snapshot id missing")
            rows = snapshot.get("positions")
            if not isinstance(rows, list) or snapshot.get("positions_count") != len(rows):
                raise PortfolioContractExposureError("open position snapshot count or rows invalid")
            raw_positions = rows
            position_state_source = "COMPLETE_SNAPSHOT"
            mark_lineage.append(position_snapshot_id)
        except (PortfolioContractExposureError, TypeError, ValueError):
            position_state_source = "INVALID_SNAPSHOT"
            issues.append("OPEN_POSITION_SNAPSHOT_INVALID_OR_INCOMPLETE")
            raw_positions = []
    elif raw_positions:
        issues.append("OPEN_POSITION_SNAPSHOT_REQUIRED")
        raw_positions = []
    elif open_positions_verified_absent is True:
        position_state_source = "EXPLICIT_VERIFIED_ABSENCE"
    else:
        issues.append("OPEN_POSITION_STATE_NOT_PROVIDED_OR_VERIFIED_ABSENT")
    for position in raw_positions:
        if not isinstance(position, dict):
            issues.append("OPEN_POSITION_INVALID")
            continue
        position_id = position.get("position_id")
        symbol = str(position.get("instrument") or "").strip().upper()
        side = str(position.get("side") or "").strip().upper()
        if (not isinstance(position_id, str) or not position_id.strip() or position_id in seen_positions
                or position_id.startswith("paper-fill:") or position_id.startswith("pending:")):
            issues.append("OPEN_POSITION_ID_MISSING_DUPLICATE_OR_RESERVED")
            continue
        seen_positions.add(position_id)
        spec, mark = specs.get(symbol), normalized_marks.get(symbol)
        if spec is None or mark is None:
            issues.append("OPEN_POSITION_SPEC_OR_MARK_MISSING:" + (symbol or "UNKNOWN"))
            continue
        if side not in {"LONG", "SHORT"}:
            issues.append("OPEN_POSITION_SIDE_INVALID:" + symbol)
            continue
        try:
            quantity = _decimal(position.get("quantity"), "position.quantity", positive=True)
            observed = _instant(position.get("observed_at", open_positions_snapshot.get("observed_at") if open_positions_snapshot else None), "position.observed_at")
            age = (cutoff - observed).total_seconds()
            if age < 0 or age > max_market_data_age_seconds:
                raise PortfolioContractExposureError("position snapshot stale or after cutoff")
            source = position.get("source", open_positions_snapshot.get("source") if open_positions_snapshot else None)
            snapshot_id = position.get("snapshot_id", open_positions_snapshot.get("snapshot_id") if open_positions_snapshot else None)
            if not isinstance(source, str) or not source.strip() or not isinstance(snapshot_id, str) or not snapshot_id.strip():
                raise PortfolioContractExposureError("position source provenance missing")
            components = _components(spec, side=side, quantity=quantity, price=mark["price"])
            _add(open_net, open_gross, components)
            records.append({
                "position_id": position_id, "instrument": symbol, "side": side,
                "quantity": str(quantity), "mark_price": str(mark["price"]),
                "source": source, "snapshot_id": snapshot_id, "kind": "OPEN_POSITION",
                "mark_snapshot_id": mark["snapshot_id"], "contract_spec_snapshot_id": spec["snapshot_id"],
                "native_components": {k: str(v) for k, v in sorted(components.items())},
            })
            mark_lineage.append(mark["snapshot_id"])
        except (PortfolioContractExposureError, TypeError, ValueError):
            issues.append("OPEN_POSITION_EVIDENCE_INVALID:" + symbol)

    paper_order_state_source = "NOT_PROVIDED"
    pending_order_count = 0
    broker_pending_order_count = 0
    filled_order_count = 0
    intent_lineage = []
    paper_fill_lineage = []
    if order_intent_store_path is not None:
        store_path = Path(order_intent_store_path)
        if not store_path.is_file():
            paper_order_state_source = "STORE_UNAVAILABLE"
            issues.append("ORDER_INTENT_STORE_NOT_FOUND")
        else:
            try:
                projection = OrderIntentEventStore(store_path).reconcile(as_of=cutoff.isoformat())
                projected_items = projection.get("intents", [])
                paper_items = [item for item in projected_items
                               if item.get("status") in (_PAPER_ACTIVE | _PAPER_FILL_STATES | {"PAPER_CLOSED"})]
                needs_fill_journal = bool(paper_items)
                journal_path = Path(paper_execution_journal_path) if paper_execution_journal_path is not None else None
                if needs_fill_journal and (journal_path is None or not journal_path.is_file()):
                    paper_order_state_source = "STORE_WITHOUT_FILL_JOURNAL"
                    issues.append("PAPER_EXECUTION_JOURNAL_REQUIRED_FOR_RECONCILIATION")
                    for item in paper_items:
                        if item.get("status") == "PAPER_CLOSED":
                            issues.append("PAPER_CLOSED_POSITION_EXIT_NOT_RECONCILED:" + str(item.get("intent_id")))
                else:
                    paper_order_state_source = "ORDER_INTENT_STORE_PLUS_FILL_JOURNAL" if needs_fill_journal else "ORDER_INTENT_STORE_ONLY"
                    journal = PaperExecutionJournal(journal_path) if needs_fill_journal else None
                    for item in projected_items:
                        intent = item.get("snapshot", {})
                        intent_id = item.get("intent_id")
                        state = item.get("status")
                        symbol = str(intent.get("instrument") or "").strip().upper()
                        if state not in _PAPER_ACTIVE | _PAPER_FILL_STATES | {"PAPER_CLOSED"}:
                            continue
                        events = journal.events_for(intent_id) if journal is not None else []
                        cutoff_events = [event for event in events
                                         if _instant(event["event_at"], "paper event timestamp") <= cutoff]
                        accepted_events = [event for event in cutoff_events if event["event_type"] == "ORDER_ACCEPTED"]
                        fills = [event for event in cutoff_events if event["event_type"] == "ENTRY_FILL"]
                        exits = [event for event in cutoff_events if event["event_type"] == "EXIT_FILL"]
                        requested = _decimal(intent.get("quantity"), "intent.quantity", positive=True)
                        intent_side = intent.get("side")
                        if intent_side not in {"BUY", "SELL"}:
                            issues.append("PAPER_ORDER_SIDE_INVALID:" + str(intent_id))
                            continue
                        if state == "PAPER_QUEUED" and cutoff_events:
                            issues.append("PAPER_QUEUED_HAS_EXECUTION_JOURNAL_EVENTS:" + str(intent_id))
                            continue
                        if state in {"PAPER_OPEN", "PAPER_PARTIAL", "PAPER_FILLED"} and len(accepted_events) != 1:
                            reason = ("PAPER_STATE_WITHOUT_DURABLE_ACCEPTANCE" if not accepted_events
                                      else "PAPER_STATE_WITH_DUPLICATE_DURABLE_ACCEPTANCE")
                            issues.append(reason + ":" + str(intent_id))
                            continue
                        if fills and state in {"CANCELLED", "EXPIRED"} and len(accepted_events) != 1:
                            issues.append("TERMINAL_PAPER_FILL_WITHOUT_UNIQUE_ACCEPTANCE:" + str(intent_id))
                            continue
                        acceptance_invalid = False
                        for accepted in accepted_events:
                            acceptance = accepted["payload"]
                            if (acceptance.get("instrument") != symbol
                                    or acceptance.get("model_version") != "paper-execution-engine/0.1.0"
                                    or not isinstance(acceptance.get("liquidity_source"), str)
                                    or not acceptance["liquidity_source"].strip()
                                    or not re.fullmatch(r"[0-9a-f]{64}", str(acceptance.get("policy_hash", "")))
                                    or not re.fullmatch(r"[0-9a-f]{64}", str(acceptance.get("bar_fingerprint", "")))):
                                issues.append("PAPER_ACCEPTANCE_EVIDENCE_INVALID:" + str(intent_id))
                                acceptance_invalid = True
                                break
                        if acceptance_invalid:
                            continue
                        filled = Decimal("0")
                        fill_invalid = False
                        for fill in fills:
                            payload = fill["payload"]
                            quantity = _decimal(payload.get("quantity"), "paper fill quantity", positive=True)
                            if payload.get("instrument") != symbol or payload.get("side") != intent_side:
                                issues.append("PAPER_FILL_INSTRUMENT_OR_SIDE_MISMATCH:" + str(intent_id))
                                fill_invalid = True
                                break
                            if (not re.fullmatch(r"[0-9a-f]{64}", str(payload.get("policy_hash", "")))
                                    or not re.fullmatch(r"[0-9a-f]{64}", str(payload.get("bar_fingerprint", "")))
                                    or not isinstance(payload.get("liquidity_source"), str)
                                    or not payload["liquidity_source"].strip()
                                    or not isinstance(payload.get("fill_kind"), str)
                                    or not payload["fill_kind"].strip()):
                                issues.append("PAPER_FILL_PROVENANCE_INVALID:" + str(intent_id))
                                fill_invalid = True
                                break
                            _decimal(payload.get("reference_price"), "paper fill reference_price", positive=True)
                            _decimal(payload.get("execution_price"), "paper fill execution_price", positive=True)
                            for cost_name in ("spread_cost", "slippage_cost", "commission"):
                                _decimal(payload.get(cost_name), "paper fill " + cost_name, nonnegative=True)
                            filled += quantity
                            expected_remaining = requested - filled
                            recorded_remaining = _decimal(
                                payload.get("remaining_quantity_after_fill"),
                                "paper fill remaining_quantity_after_fill", nonnegative=True)
                            if expected_remaining < 0 or recorded_remaining != expected_remaining:
                                issues.append("PAPER_FILL_REMAINING_QUANTITY_MISMATCH:" + str(intent_id))
                                fill_invalid = True
                                break
                        if fill_invalid:
                            continue
                        if filled > requested:
                            issues.append("PAPER_FILLED_QUANTITY_EXCEEDS_INTENT:" + str(intent_id))
                            continue
                        exited = Decimal("0")
                        exit_invalid = False
                        for exit_event in exits:
                            payload = exit_event["payload"]
                            quantity = _decimal(payload.get("quantity"), "paper exit quantity", positive=True)
                            if payload.get("instrument") != symbol or payload.get("side") != intent_side:
                                issues.append("PAPER_EXIT_INSTRUMENT_OR_SIDE_MISMATCH:" + str(intent_id))
                                exit_invalid = True
                                break
                            if (not re.fullmatch(r"[0-9a-f]{64}", str(payload.get("policy_hash", "")))
                                    or not re.fullmatch(r"[0-9a-f]{64}", str(payload.get("bar_fingerprint", "")))
                                    or not isinstance(payload.get("liquidity_source"), str)
                                    or not payload["liquidity_source"].strip()
                                    or payload.get("reason") not in {"STOP_GAP", "STOP_TOUCHED", "TARGET_GAP", "TARGET_TOUCHED"}):
                                issues.append("PAPER_EXIT_PROVENANCE_INVALID:" + str(intent_id))
                                exit_invalid = True
                                break
                            for name in ("execution_price", "gross_pnl", "allocated_entry_cost", "exit_cost", "net_realized_pnl"):
                                _decimal(payload.get(name), "paper exit " + name, positive=name == "execution_price", nonnegative=name in {"allocated_entry_cost", "exit_cost"})
                            exited += quantity
                            if exited > filled:
                                issues.append("PAPER_EXIT_QUANTITY_EXCEEDS_ENTRY_FILLS:" + str(intent_id))
                                exit_invalid = True
                                break
                            if _decimal(payload.get("remaining_position_quantity"), "paper exit remaining", nonnegative=True) != filled - exited:
                                issues.append("PAPER_EXIT_REMAINING_QUANTITY_MISMATCH:" + str(intent_id))
                                exit_invalid = True
                                break
                        if exit_invalid:
                            continue
                        open_filled = filled - exited
                        if state == "PAPER_CLOSED" and (open_filled != 0 or filled == 0):
                            issues.append("PAPER_CLOSED_POSITION_EXIT_NOT_RECONCILED:" + str(intent_id))
                            continue
                        if state in (_PAPER_ACTIVE | {"PAPER_FILLED"}) and open_filled == 0 and filled > 0:
                            issues.append("PAPER_OPEN_STATE_WITHOUT_REMAINING_POSITION:" + str(intent_id))
                            continue
                        if state in {"PAPER_QUEUED", "PAPER_OPEN"} and filled != 0:
                            issues.append("PAPER_ORDER_STATE_FILL_MISMATCH:" + str(intent_id))
                            continue
                        if state == "PAPER_PARTIAL" and not (Decimal("0") < filled < requested):
                            issues.append("PAPER_PARTIAL_QUANTITY_MISMATCH:" + str(intent_id))
                            continue
                        if state == "PAPER_FILLED" and filled != requested:
                            issues.append("PAPER_FILLED_QUANTITY_MISMATCH:" + str(intent_id))
                            continue
                        if open_filled > 0 and state in _PAPER_FILL_STATES:
                            spec, mark = specs.get(symbol), normalized_marks.get(symbol)
                            if spec is None or mark is None:
                                issues.append("PAPER_POSITION_SPEC_OR_MARK_MISSING:" + symbol)
                                continue
                            side = "BUY" if intent.get("side") == "BUY" else "SELL"
                            components = _components(spec, side=side, quantity=open_filled, price=mark["price"])
                            _add(open_net, open_gross, components)
                            filled_order_count += 1
                            records.append({
                                "position_id": "paper-fill:" + str(intent_id), "instrument": symbol,
                                "side": side, "quantity": str(open_filled), "mark_price": str(mark["price"]),
                                "source": "PAPER_EXECUTION_JOURNAL", "snapshot_id": fills[-1]["event_hash"] if fills else None,
                                "mark_snapshot_id": mark["snapshot_id"], "contract_spec_snapshot_id": spec["snapshot_id"],
                                "kind": "PAPER_FILLED_POSITION",
                                "native_components": {k: str(v) for k, v in sorted(components.items())},
                            })
                            paper_fill_lineage.extend(event["event_hash"] for event in fills)
                            mark_lineage.append(mark["snapshot_id"])
                        if state in _PAPER_ACTIVE:
                            residual = requested - filled
                            if residual <= 0:
                                issues.append("PAPER_PENDING_RESIDUAL_INVALID:" + str(intent_id))
                                continue
                            spec, mark = specs.get(symbol), normalized_marks.get(symbol)
                            if spec is None or mark is None:
                                issues.append("PENDING_ORDER_SPEC_OR_MARK_MISSING:" + symbol)
                                continue
                            side = "BUY" if intent.get("side") == "BUY" else "SELL"
                            components = _components(spec, side=side, quantity=residual, price=mark["price"])
                            _add(pending_net, pending_gross, components)
                            pending_order_count += 1
                            records.append({
                                "position_id": "pending:" + str(intent_id), "instrument": symbol,
                                "side": side, "quantity": str(residual), "mark_price": str(mark["price"]),
                                "source": "ORDER_INTENT_EVENT_STORE", "snapshot_id": item.get("event_hash"),
                                "mark_snapshot_id": mark["snapshot_id"], "contract_spec_snapshot_id": spec["snapshot_id"],
                                "kind": "PENDING_ORDER_RESIDUAL",
                                "native_components": {k: str(v) for k, v in sorted(components.items())},
                            })
                        if item.get("event_hash"):
                            intent_lineage.append(item["event_hash"])
            except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
                issues.append("PAPER_ORDER_RECONCILIATION_FAILED:" + type(exc).__name__)
    elif pending_orders_verified_absent is True:
        paper_order_state_source = "EXPLICIT_VERIFIED_ABSENCE"
    else:
        issues.append("PAPER_ORDER_STATE_NOT_PROVIDED_OR_VERIFIED_ABSENT")

    # Broker pending orders are a separate exposure source from MIATS paper intents.
    # They must be represented by a complete read-only snapshot or explicitly absent.
    broker_pending_state_source = "NOT_PROVIDED"
    if broker_pending_orders_snapshot is not None:
        snapshot = broker_pending_orders_snapshot
        try:
            if (not isinstance(snapshot, dict) or snapshot.get("status") != "VALID" or snapshot.get("complete") is not True
                    or snapshot.get("quality_status") != "VALID"
                    or snapshot.get("freshness_status") != "FRESH"):
                raise PortfolioContractExposureError("broker pending-order snapshot is not complete and valid")
            snapshot_at = _instant(snapshot.get("observed_at"), "broker pending-order snapshot observed_at")
            snapshot_age = (cutoff - snapshot_at).total_seconds()
            if snapshot_age < 0 or snapshot_age > max_market_data_age_seconds:
                raise PortfolioContractExposureError("broker pending-order snapshot stale or after cutoff")
            if not isinstance(snapshot.get("source"), str) or not snapshot["source"].strip():
                raise PortfolioContractExposureError("broker pending-order source missing")
            snapshot_id = snapshot.get("snapshot_id")
            if not isinstance(snapshot_id, str) or not snapshot_id.strip():
                raise PortfolioContractExposureError("broker pending-order snapshot id missing")
            orders = snapshot.get("orders")
            broker_pending_state_source = "COMPLETE_SNAPSHOT"
            if not isinstance(orders, list) or snapshot.get("orders_count") != len(orders):
                raise PortfolioContractExposureError("broker pending order count or rows invalid")
            mark_lineage.append(snapshot_id)
            seen_broker_orders = set()
            for order in orders:
                if not isinstance(order, dict):
                    raise PortfolioContractExposureError("broker pending order row invalid")
                order_id = order.get("order_id")
                symbol = str(order.get("instrument") or "").strip().upper()
                side = str(order.get("side") or "").strip().upper()
                if not isinstance(order_id, str) or not order_id.strip() or order_id in seen_broker_orders:
                    raise PortfolioContractExposureError("broker order identity missing or duplicate")
                seen_broker_orders.add(order_id)
                if side not in {"BUY", "SELL"}:
                    raise PortfolioContractExposureError("broker pending order side invalid")
                observed = _instant(order.get("observed_at"), "broker order observed_at")
                if observed > cutoff or (cutoff - observed).total_seconds() > max_market_data_age_seconds:
                    raise PortfolioContractExposureError("broker pending order snapshot stale or future")
                if not isinstance(order.get("source"), str) or not order["source"].strip():
                    raise PortfolioContractExposureError("broker pending order source missing")
                if not isinstance(order.get("snapshot_id"), str) or not order["snapshot_id"].strip():
                    raise PortfolioContractExposureError("broker pending order provenance missing")
                spec, mark = specs.get(symbol), normalized_marks.get(symbol)
                if spec is None or mark is None:
                    raise PortfolioContractExposureError("broker pending order instrument metadata or mark missing")
                remaining = _decimal(order.get("remaining_quantity"), "broker order remaining_quantity", positive=True)
                components = _components(spec, side=side, quantity=remaining, price=mark["price"])
                _add(pending_net, pending_gross, components)
                broker_pending_order_count += 1
                records.append({
                    "position_id": "broker-pending:" + order_id, "instrument": symbol,
                    "side": side, "quantity": str(remaining), "mark_price": str(mark["price"]),
                    "source": order["source"], "snapshot_id": order["snapshot_id"],
                    "mark_snapshot_id": mark["snapshot_id"], "contract_spec_snapshot_id": spec["snapshot_id"],
                    "kind": "BROKER_PENDING_ORDER",
                    "native_components": {k: str(v) for k, v in sorted(components.items())},
                })
                mark_lineage.extend([mark["snapshot_id"], order["snapshot_id"]])
        except (PortfolioContractExposureError, KeyError, TypeError, ValueError):
            broker_pending_state_source = "INVALID_SNAPSHOT"
            issues.append("BROKER_PENDING_ORDER_SNAPSHOT_INVALID_OR_INCOMPLETE")
    elif broker_pending_orders_verified_absent is True:
        broker_pending_state_source = "EXPLICIT_VERIFIED_ABSENCE"
    else:
        issues.append("BROKER_PENDING_ORDER_STATE_NOT_PROVIDED_OR_VERIFIED_ABSENT")

    total_net = dict(open_net)
    total_gross = dict(open_gross)
    for currency, amount in pending_net.items():
        total_net[currency] = total_net.get(currency, Decimal("0")) + amount
    for currency, amount in pending_gross.items():
        total_gross[currency] = total_gross.get(currency, Decimal("0")) + amount

    normalized_fx = []
    fx_pair_seen = set()
    if not isinstance(fx_snapshots, (list, tuple)):
        issues.append("FX_SNAPSHOT_COLLECTION_INVALID")
        fx_snapshots = []
    for raw in fx_snapshots:
        try:
            fx = raw if isinstance(raw, FxConversionSnapshot) else FxConversionSnapshot(
                base_currency=str(raw["base_currency"]).upper(),
                quote_currency=str(raw["quote_currency"]).upper(),
                rate=_decimal(raw["rate"], "fx.rate", positive=True),
                observed_at=raw["observed_at"], source=raw["source"], snapshot_id=raw["snapshot_id"],
                quality_status=raw.get("quality_status"),
                freshness_status=raw.get("freshness_status"),
            )
            if (not isinstance(fx.base_currency, str) or not re.fullmatch(r"[A-Za-z]{3}", fx.base_currency)
                    or not isinstance(fx.quote_currency, str) or not re.fullmatch(r"[A-Za-z]{3}", fx.quote_currency)):
                raise PortfolioContractExposureError("FX currency code invalid")
            pair = tuple(sorted((fx.base_currency.upper(), fx.quote_currency.upper())))
            if pair[0] == pair[1]:
                raise PortfolioContractExposureError("FX currency pair cannot be identical")
            if pair in fx_pair_seen:
                issues.append("DUPLICATE_OR_AMBIGUOUS_FX_PAIR:" + "|".join(pair))
            fx_pair_seen.add(pair)
            normalized_fx.append(fx)
        except (AttributeError, KeyError, TypeError, ValueError, PortfolioContractExposureError):
            issues.append("FX_SNAPSHOT_INVALID")

    if issues:
        fx_open = fx_pending = fx_net = fx_gross = None
    else:
        fx_open = _to_fx_result(open_net, account, normalized_fx, cutoff, max_fx_age_seconds)
        fx_pending = _to_fx_result(pending_net, account, normalized_fx, cutoff, max_fx_age_seconds)
        fx_net = _to_fx_result(total_net, account, normalized_fx, cutoff, max_fx_age_seconds)
        fx_gross = _to_fx_result(total_gross, account, normalized_fx, cutoff, max_fx_age_seconds)
        for label, result in (("OPEN", fx_open), ("PENDING", fx_pending), ("NET", fx_net), ("GROSS", fx_gross)):
            if result.status != "PASS_FOR_RISK_REVIEW":
                issues.extend(label + ":" + code for code in result.reason_codes)

    per_currency = {}
    for currency in sorted(set(open_net) | set(open_gross) | set(pending_net) | set(pending_gross)):
        per_currency[currency] = {
            "open_net": str(open_net.get(currency, Decimal("0"))),
            "open_gross": str(open_gross.get(currency, Decimal("0"))),
            "pending_net": str(pending_net.get(currency, Decimal("0"))),
            "pending_gross": str(pending_gross.get(currency, Decimal("0"))),
            "combined_net": str(total_net.get(currency, Decimal("0"))),
            "combined_gross": str(total_gross.get(currency, Decimal("0"))),
        }

    all_lineage = sorted(set(spec_lineage + mark_lineage + intent_lineage + paper_fill_lineage
                             + [fx.snapshot_id for fx in normalized_fx if fx.snapshot_id]))
    packet = {
        "schema_version": SCHEMA,
        "as_of": cutoff.isoformat(),
        "status": "PASS_FOR_REVIEW" if not issues else "BLOCKED",
        "reason_codes": sorted(set(issues)),
        "account_currency": account,
        "instrument_models": {symbol: {
            "calculation_mode": spec["calculation_mode"],
            "base_currency": spec["base_currency"], "quote_currency": spec["quote_currency"],
            "contract_size": str(spec["contract_size"]), "source": spec["source"],
            "snapshot_id": spec["snapshot_id"],
        } for symbol, spec in sorted(specs.items())},
        "open_position_snapshot_id": position_snapshot_id,
        "evidence_coverage": {
            "open_positions": position_state_source,
            "paper_orders": paper_order_state_source,
            "broker_pending_orders": broker_pending_state_source,
        },
        "record_count": len(records),
        "pending_order_count": pending_order_count + broker_pending_order_count,
        "paper_pending_order_count": pending_order_count,
        "broker_pending_order_count": broker_pending_order_count,
        "filled_paper_order_count": filled_order_count,
        "records": records,
        "native_exposure_by_currency": per_currency,
        "account_currency_equivalent": {
            "open_net": str(fx_open.converted_account_exposure) if fx_open and fx_open.converted_account_exposure is not None and not issues else None,
            "pending_net": str(fx_pending.converted_account_exposure) if fx_pending and fx_pending.converted_account_exposure is not None and not issues else None,
            "combined_net": str(fx_net.converted_account_exposure) if fx_net and fx_net.converted_account_exposure is not None and not issues else None,
            "combined_gross": str(fx_gross.converted_account_exposure) if fx_gross and fx_gross.converted_account_exposure is not None and not issues else None,
        },
        "lineage_ids": all_lineage,
        "interpretation": {
            "FOREX": "Signed base units and opposing quote-currency notional; contract size is explicit.",
            "LINEAR_CFD": "Signed quote-currency notional using explicit contract size and mark.",
            "PAPER": "Verified entry fills are treated as open paper positions; only unfilled residual quantity remains pending.",
            "BROKER_PENDING": "Only complete, fresh, read-only broker pending-order snapshots or an explicit absence assertion are accepted.",
            "limits": "Not stop-loss risk, margin requirement, VaR, PnL, or permission to place an order.",
        },
        "policy": {
            "read_only": True, "execution_authorized": False,
            "order_submission_allowed": False, "broker_connection_allowed": False,
            "live_trading_enabled": False,
        },
    }
    packet["exposure_hash"] = _hash(packet)
    return packet
