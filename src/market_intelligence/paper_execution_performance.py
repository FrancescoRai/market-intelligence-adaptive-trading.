"""Read-only performance projection for the append-only paper execution journal.

Results are grouped by instrument and expressed in native price-times-quantity
units. They are not account-currency PnL, R multiples, or evidence of trading edge.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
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
        realized_legs: list[dict[str, str]] = []
        metadata = intent.get("metadata") if isinstance(intent.get("metadata"), dict) else {}
        # The decision-to-intent bridge keeps operator metadata nested so it
        # cannot overwrite bridge provenance. Read the explicit stop from
        # either supported representation; never infer it from stop_price,
        # which may be an entry trigger rather than protective risk.
        operator_metadata = metadata.get("operator_supplied_metadata")
        stop_raw = metadata.get("protective_stop_price")
        if stop_raw is None and isinstance(operator_metadata, dict):
            stop_raw = operator_metadata.get("protective_stop_price")
        risk_legs: list[dict[str, Any]] = []
        if stop_raw is not None:
            stop_value = _number(stop_raw, "protective stop", nonnegative=True)
            for entry in entries:
                entry_price = _number(entry["payload"].get("execution_price"), "entry price", nonnegative=True)
                quantity = _number(entry["payload"].get("quantity"), "entry quantity", nonnegative=True)
                protective_side_valid = (stop_value < entry_price if intent.get("side") == "BUY"
                                         else stop_value > entry_price if intent.get("side") == "SELL" else False)
                risk_legs.append({"event_at":entry["event_at"],
                    "planned_price_risk_native":str(abs(entry_price-stop_value)*quantity),
                    "event_hash":entry["event_hash"],"protective_side_valid":protective_side_valid})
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
            native_leg = _number(payload.get("net_realized_pnl"), "net realized PnL")
            realized += native_leg
            realized_legs.append({"event_at":event["event_at"],"net_realized_pnl_native":str(native_leg),"event_hash":event["event_hash"]})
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
                "decision_id": intent.get("decision_id"), "scenario_id": intent.get("scenario_id"),
                "lifecycle_status": state,
                "closed_at": last_exit_at, "entry_quantity": str(entry_quantity),
                "exit_fill_count": len(exits), "exit_reasons": exit_reasons,
                "net_realized_pnl_native": str(realized),
                "realized_legs": realized_legs,
                "planned_risk_legs": risk_legs,
                "pnl_unit": "native_price_times_quantity",
            })
        elif open_quantity > 0:
            if state not in {"PAPER_PARTIAL", "PAPER_FILLED", "CANCELLED", "EXPIRED"}:
                raise PaperPerformanceError("open position is inconsistent with order lifecycle: " + intent_id)
            open_rows.append({
                "intent_id": intent_id, "instrument": intent["instrument"], "side": intent["side"],
                "decision_id": intent.get("decision_id"), "scenario_id": intent.get("scenario_id"),
                "order_status": state, "entry_quantity": str(entry_quantity),
                "exit_quantity": str(exit_quantity), "open_quantity": str(open_quantity),
                "unfilled_residual_quantity": str(max(Decimal("0"), requested_quantity - entry_quantity))
                    if state == "PAPER_PARTIAL" else "0",
                "realized_pnl_to_date_native": str(realized), "exit_fill_count": len(exits),
                "realized_legs": realized_legs,
                "planned_risk_legs": risk_legs,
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


def load_runtime_paper_performance(*, orders_db: str | None, journal_db: str | None, as_of: str) -> dict[str, Any]:
    """Produce a read-only runtime projection from explicitly selected journals."""
    base = {"schema_version": SCHEMA, "as_of": as_of, "execution_authorized": False,
            "live_trading_enabled": False, "read_only": True}
    if orders_db is None and journal_db is None:
        return {**base, "status": "NOT_CONFIGURED", "reason_codes": ["PAPER_PERFORMANCE_DATABASES_NOT_CONFIGURED"]}
    if not orders_db or not journal_db:
        return {**base, "status": "BLOCKED", "reason_codes": ["PAPER_PERFORMANCE_DATABASE_PAIR_REQUIRED"]}
    order_path, journal_path = Path(orders_db).expanduser().resolve(), Path(journal_db).expanduser().resolve()
    if not order_path.is_file() or not journal_path.is_file():
        return {**base, "status": "BLOCKED", "reason_codes": ["PAPER_PERFORMANCE_DATABASE_MISSING"]}
    try:
        for path, required_table in ((order_path, "order_intent_events"), (journal_path, "paper_execution_events")):
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as connection:
                names = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if required_table not in names:
                    raise PaperPerformanceError("required journal table missing: " + required_table)
        report = build_paper_execution_performance(
            order_store=OrderIntentEventStore(order_path, initialize=False, readonly=True),
            journal=PaperExecutionJournal(journal_path, initialize=False, readonly=True), as_of=as_of)
        return report
    except Exception as exc:
        return {**base, "status": "BLOCKED", "reason_codes": ["PAPER_PERFORMANCE_RECONSTRUCTION_FAILED"],
                "error_type": type(exc).__name__}


def value_paper_performance(report: dict[str, Any], *, valuation_input: dict[str, Any],
                            max_fx_age_seconds: int = 300,
                            max_spec_age_seconds: int = 86400) -> dict[str, Any]:
    """Value closed paper trades in account currency using explicit PIT inputs.

    Each realized exit leg is converted at its own event time. Contract/PnL
    multipliers and currency are caller-supplied, versioned metadata; no symbol
    parsing or implicit FX route is permitted. If any trade cannot be valued,
    the packet withholds aggregate account-currency metrics.
    """
    from .currency_exposure_contract import FxConversionSnapshot, convert_currency_exposure

    if not isinstance(report, dict) or not isinstance(report.get("closed_trades"), list):
        raise PaperPerformanceError("performance report is invalid")
    if not isinstance(valuation_input, dict):
        raise PaperPerformanceError("valuation input must be an object")
    account = valuation_input.get("account_currency")
    if not isinstance(account, str) or len(account.strip()) != 3 or not account.strip().isalpha():
        raise PaperPerformanceError("account_currency must be an explicit three-letter code")
    account = account.strip().upper()
    specs = valuation_input.get("instrument_specs")
    fx_rows = valuation_input.get("fx_snapshots", [])
    if not isinstance(specs, dict) or not isinstance(fx_rows, list):
        raise PaperPerformanceError("instrument_specs map and fx_snapshots list are required")
    if (isinstance(max_fx_age_seconds, bool) or not isinstance(max_fx_age_seconds, int)
            or max_fx_age_seconds < 0 or isinstance(max_spec_age_seconds, bool)
            or not isinstance(max_spec_age_seconds, int) or max_spec_age_seconds < 0):
        raise PaperPerformanceError("valuation age policies must be nonnegative integer seconds")
    cutoff = _instant(report.get("as_of"))
    fx_snapshots = []
    for row in fx_rows:
        if not isinstance(row, dict):
            raise PaperPerformanceError("FX snapshots must contain objects")
        try:
            fx_snapshots.append(FxConversionSnapshot(
                base_currency=row["base_currency"], quote_currency=row["quote_currency"],
                rate=Decimal(str(row["rate"])), observed_at=row["observed_at"],
                source=row["source"], snapshot_id=row["snapshot_id"],
                quality_status=row.get("quality_status", "VALID"),
                freshness_status=row.get("freshness_status", "FRESH"),
            ))
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise PaperPerformanceError("FX snapshot schema or decimal invalid") from exc
    fx_snapshots.sort(key=lambda item: (_instant(item.observed_at), item.base_currency.upper(),
                                        item.quote_currency.upper(), item.snapshot_id))

    trade_results = []
    for trade in report["closed_trades"]:
        if not isinstance(trade, dict):
            raise PaperPerformanceError("closed trade record is malformed")
        instrument = str(trade.get("instrument", "")).upper()
        spec = specs.get(instrument)
        reasons = []
        if not isinstance(spec, dict):
            reasons.append("INSTRUMENT_VALUATION_SPEC_MISSING")
        else:
            try:
                spec_at = _instant(spec.get("observed_at"))
                multiplier = _number(spec.get("pnl_multiplier"), "P&L multiplier", nonnegative=True)
                currency = spec.get("pnl_currency")
                if spec_at > cutoff:
                    reasons.append("INSTRUMENT_SPEC_AFTER_CUTOFF")
                elif (cutoff - spec_at).total_seconds() > max_spec_age_seconds:
                    reasons.append("INSTRUMENT_SPEC_STALE")
                if multiplier <= 0:
                    reasons.append("P&L_MULTIPLIER_INVALID")
                if (not isinstance(currency, str) or len(currency) != 3 or not currency.isalpha()
                        or not isinstance(spec.get("spec_id"), str) or not spec["spec_id"].strip()
                        or not isinstance(spec.get("source"), str) or not spec["source"].strip()
                        or spec.get("quality_status") != "VALID"):
                    reasons.append("INSTRUMENT_SPEC_INVALID")
            except (TypeError, ValueError, PaperPerformanceError):
                reasons.append("INSTRUMENT_SPEC_INVALID")
        converted_total = Decimal("0")
        used_fx_ids = set()
        if not reasons:
            currency = currency.upper()
            legs = trade.get("realized_legs")
            if not isinstance(legs, list) or not legs:
                reasons.append("REALIZED_PNL_LEGS_MISSING")
            else:
                for leg in legs:
                    if not isinstance(leg, dict):
                        reasons.append("REALIZED_PNL_LEG_INVALID"); break
                    try:
                        event_at = _instant(leg.get("event_at"))
                        if event_at > cutoff:
                            reasons.append("REALIZED_PNL_LEG_AFTER_CUTOFF"); break
                        native_amount = _number(leg.get("net_realized_pnl_native"), "realized PnL") * multiplier
                        converted = convert_currency_exposure(
                            {currency: native_amount}, account, tuple(fx_snapshots),
                            event_at.isoformat(), max_age_seconds=max_fx_age_seconds,
                        )
                        if converted.status != "PASS_FOR_RISK_REVIEW":
                            reasons.extend(converted.reason_codes); break
                        converted_total += converted.converted_account_exposure
                        used_fx_ids.update(converted.used_fx_snapshot_ids)
                    except (TypeError, ValueError, PaperPerformanceError):
                        reasons.append("REALIZED_PNL_LEG_INVALID"); break
        risk_reasons = []
        account_risk = Decimal("0")
        risk_legs = trade.get("planned_risk_legs")
        if reasons:
            risk_reasons.append("MONETARY_PNL_UNAVAILABLE")
        elif not isinstance(risk_legs, list) or not risk_legs:
            risk_reasons.append("PROTECTIVE_STOP_RISK_NOT_RECORDED")
        else:
            for leg in risk_legs:
                if not isinstance(leg, dict) or leg.get("protective_side_valid") is not True:
                    risk_reasons.append("PROTECTIVE_STOP_GEOMETRY_INVALID"); break
                try:
                    risk_at = _instant(leg.get("event_at"))
                    if risk_at > cutoff:
                        risk_reasons.append("ENTRY_RISK_LEG_AFTER_CUTOFF"); break
                    amount = _number(leg.get("planned_price_risk_native"), "planned price risk", nonnegative=True) * multiplier
                    converted_risk = convert_currency_exposure(
                        {currency:amount}, account, tuple(fx_snapshots), risk_at.isoformat(),
                        max_age_seconds=max_fx_age_seconds,
                    )
                    if converted_risk.status != "PASS_FOR_RISK_REVIEW":
                        risk_reasons.extend(converted_risk.reason_codes); break
                    account_risk += converted_risk.converted_account_exposure
                    used_fx_ids.update(converted_risk.used_fx_snapshot_ids)
                except (TypeError, ValueError, PaperPerformanceError):
                    risk_reasons.append("PLANNED_RISK_LEG_INVALID"); break
            if not risk_reasons and account_risk <= 0:
                risk_reasons.append("PLANNED_RISK_DENOMINATOR_NOT_POSITIVE")
        r_multiple = (converted_total / account_risk
                     if not reasons and not risk_reasons and account_risk > 0 else None)
        trade_results.append({
            "intent_id":trade.get("intent_id"),"decision_id":trade.get("decision_id"),
            "scenario_id":trade.get("scenario_id"),"instrument":instrument,
            "side":trade.get("side"),"closed_at":trade.get("closed_at"),
            "status":"AVAILABLE" if not reasons else "BLOCKED",
            "net_realized_pnl_account_currency":str(converted_total) if not reasons else None,
            "pnl_currency":account if not reasons else None,
            "instrument_spec_id":spec.get("spec_id") if isinstance(spec, dict) and not reasons else None,
            "fx_snapshot_ids":sorted(used_fx_ids),"reason_codes":sorted(set(reasons)),
            "planned_price_risk_account_currency":str(account_risk) if not risk_reasons else None,
            "net_realized_r_multiple":str(r_multiple) if r_multiple is not None else None,
            "r_status":"AVAILABLE" if r_multiple is not None else "BLOCKED",
            "r_reason_codes":sorted(set(risk_reasons)),
        })

    blocked = [row for row in trade_results if row["status"] != "AVAILABLE"]
    r_blocked = [row for row in trade_results if row["r_status"] != "AVAILABLE"]
    groups = []
    if not blocked:
        grouped: dict[tuple[str, str], list[Decimal]] = {}
        for row in trade_results:
            grouped.setdefault((row["instrument"], row["side"]), []).append(
                Decimal(row["net_realized_pnl_account_currency"]))
        for (instrument, side), values in sorted(grouped.items()):
            profits = sum((x for x in values if x > 0), Decimal("0"))
            losses = abs(sum((x for x in values if x < 0), Decimal("0")))
            groups.append({"instrument":instrument,"side":side,"currency":account,
                "closed_trade_count":len(values),"wins":sum(x > 0 for x in values),
                "losses":sum(x < 0 for x in values),"breakeven":sum(x == 0 for x in values),
                "expectancy":str(sum(values, Decimal("0"))/len(values)) if values else None,
                "gross_profit":str(profits),"gross_loss":str(losses),
                "profit_factor":str(profits/losses) if losses else None})
    r_groups = []
    r_group_keys = sorted({(row["instrument"], row["side"]) for row in trade_results})
    for instrument, side in r_group_keys:
        rows = [row for row in trade_results if row["instrument"] == instrument and row["side"] == side]
        if any(row["r_status"] != "AVAILABLE" for row in rows):
            r_groups.append({"instrument":instrument,"side":side,"status":"BLOCKED",
                "closed_trade_count":len(rows),"expectancy_r":None})
            continue
        values = [Decimal(row["net_realized_r_multiple"]) for row in rows]
        r_groups.append({"instrument":instrument,"side":side,"status":"AVAILABLE",
            "closed_trade_count":len(values),"expectancy_r":str(sum(values, Decimal("0"))/len(values)),
            "wins":sum(value > 0 for value in values),"losses":sum(value < 0 for value in values),
            "breakeven":sum(value == 0 for value in values)})
    packet = {
        "schema_version":"paper-monetary-valuation/0.1.0",
        "status":"AVAILABLE" if not blocked else "BLOCKED",
        "as_of":report.get("as_of"),"account_currency":account,
        "trade_count":len(trade_results),"blocked_trade_count":len(blocked),
        "trade_results":trade_results,"by_instrument_and_side":groups,
        "r_status":"AVAILABLE" if trade_results and not r_blocked else "BLOCKED" if trade_results else "NOT_APPLICABLE",
        "r_blocked_trade_count":len(r_blocked),"r_metrics_by_instrument_and_side":r_groups,
        "input_hash":_hash(valuation_input),"source_report_hash":report.get("report_hash"),
        "max_fx_age_seconds":max_fx_age_seconds,"max_spec_age_seconds":max_spec_age_seconds,
        "limitations":[
            "Valuation applies the explicit supplied P&L multiplier and currency; it does not infer a contract model from the symbol.",
            "Paper execution costs are assumed to share the native P&L unit before the supplied multiplier; commissions in another currency require a separate cost ledger.",
            "R uses gross planned stop-distance price risk as its denominator; fees and funding are included only in the net outcome numerator.",
            "Account-currency valuation is descriptive and is not a broker statement or evidence of edge.",
        ],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    packet["valuation_hash"] = _hash(packet)
    return packet
