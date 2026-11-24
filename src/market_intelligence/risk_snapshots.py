"""Pure, read-only normalization for Risk Engine input snapshots.

This module does not connect to MT5, persist data, calculate risk, or execute orders.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from typing import Any, Iterable, Mapping


SCHEMA_VERSION = 1
NORMALIZER_VERSION = "1"


@dataclass(frozen=True)
class SnapshotEnvelope:
    schema_name: str
    schema_version: int
    snapshot_id: str
    source: str
    source_api: str
    broker: str | None
    server: str | None
    account_scope: str
    observed_at: str
    received_at: str
    source_time: str | None
    freshness_status: str
    quality_status: str
    missing_fields: tuple[str, ...]
    warnings: tuple[str, ...]
    normalizer_version: str = NORMALIZER_VERSION


@dataclass(frozen=True)
class AccountSnapshot:
    envelope: SnapshotEnvelope
    account_currency: str | None
    balance: Decimal | None
    equity: Decimal | None
    margin_used: Decimal | None
    margin_free: Decimal | None
    margin_level_percent: Decimal | None
    leverage: int | None


@dataclass(frozen=True)
class InstrumentRiskSnapshot:
    envelope: SnapshotEnvelope
    symbol: str
    currency_base: str | None
    currency_profit: str | None
    currency_margin: str | None
    point: Decimal | None
    digits: int | None
    trade_tick_size: Decimal | None
    trade_tick_value_raw: Decimal | None
    trade_tick_value_profit: Decimal | None
    trade_tick_value_loss: Decimal | None
    tick_value_currency: str | None
    tick_value_unit: str | None
    contract_size: Decimal | None
    volume_min: Decimal | None
    volume_max: Decimal | None
    volume_step: Decimal | None
    trade_mode: int | None
    trade_calc_mode: int | None


@dataclass(frozen=True)
class OpenPosition:
    ticket: str | None
    symbol: str | None
    side: str | None
    volume: Decimal | None
    price_open: Decimal | None
    price_current: Decimal | None
    stop_loss_raw: Decimal | None
    stop_loss: Decimal | None
    stop_loss_status: str
    take_profit_raw: Decimal | None
    take_profit: Decimal | None
    take_profit_status: str
    profit: Decimal | None
    swap: Decimal | None
    time_opened: str | None
    time_updated: str | None
    missing_fields: tuple[str, ...]


@dataclass(frozen=True)
class OpenPositionExposureSnapshot:
    envelope: SnapshotEnvelope
    query_status: str
    coverage: str
    positions_count: int | None
    positions: tuple[OpenPosition, ...]


def _value(obj: Any, name: str) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(name)
    return getattr(obj, name, None)


def _decimal(value: Any) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return result if result.is_finite() else None


def _integer(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = int(value)
    except (ValueError, TypeError, OverflowError):
        return None
    if str(result) != str(value) and not isinstance(value, int):
        return None
    return result


def _iso_utc(value: str | datetime | None) -> str:
    if value is None:
        value = datetime.now(timezone.utc)
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if parsed.tzinfo is None:
        raise ValueError("Snapshot timestamps must be timezone-aware")
    return parsed.astimezone(timezone.utc).isoformat()


def _snapshot_id(schema_name: str, payload: Mapping[str, Any]) -> str:
    canonical = json.dumps(
        {"schema_name": schema_name, "schema_version": SCHEMA_VERSION, **payload},
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _envelope(
    schema_name: str,
    payload: Mapping[str, Any],
    *,
    source: str,
    source_api: str,
    broker: str | None,
    server: str | None,
    account_scope: str,
    observed_at: str | datetime | None,
    received_at: str | datetime | None,
    source_time: str | datetime | None,
    freshness_status: str,
    quality_status: str,
    missing_fields: Iterable[str],
    warnings: Iterable[str] = (),
) -> SnapshotEnvelope:
    if freshness_status not in {"FRESH", "STALE", "UNKNOWN"}:
        raise ValueError("Unsupported snapshot freshness status")
    if not source.strip() or not source_api.strip() or not account_scope.strip():
        raise ValueError("Snapshot source, source_api and account_scope are required")
    observed = _iso_utc(observed_at)
    received = _iso_utc(received_at)
    source_stamp = _iso_utc(source_time) if source_time is not None else None
    missing_set = set(missing_fields)
    if not isinstance(broker, str) or not broker.strip():
        missing_set.add("broker")
    if not isinstance(server, str) or not server.strip():
        missing_set.add("server")
    if quality_status == "VALID" and missing_set:
        quality_status = "PARTIAL"
    missing = tuple(sorted(missing_set))
    warning_items = tuple(warnings)
    identity_payload = {
        **payload,
        "source": source,
        "source_api": source_api,
        "broker": broker,
        "server": server,
        "account_scope": account_scope,
        "observed_at": observed,
        "received_at": received,
        "source_time": source_stamp,
        "normalizer_version": NORMALIZER_VERSION,
        "freshness_status": freshness_status,
        "quality_status": quality_status,
        "missing_fields": missing,
        "warnings": warning_items,
    }
    return SnapshotEnvelope(
        schema_name=schema_name,
        schema_version=SCHEMA_VERSION,
        snapshot_id=_snapshot_id(schema_name, identity_payload),
        source=source,
        source_api=source_api,
        broker=broker,
        server=server,
        account_scope=account_scope,
        observed_at=observed,
        received_at=received,
        source_time=source_stamp,
        freshness_status=freshness_status,
        quality_status=quality_status,
        missing_fields=missing,
        warnings=warning_items,
    )


def build_account_snapshot(
    account: Any,
    *,
    source: str,
    broker: str | None,
    server: str | None,
    account_scope: str,
    observed_at: str | datetime | None = None,
    received_at: str | datetime | None = None,
    freshness_status: str = "UNKNOWN",
) -> AccountSnapshot:
    fields = {
        "balance": _decimal(_value(account, "balance")),
        "equity": _decimal(_value(account, "equity")),
        "margin_used": _decimal(_value(account, "margin")),
        "margin_free": _decimal(_value(account, "margin_free")),
        "margin_level_percent": _decimal(_value(account, "margin_level")),
    }
    currency = _value(account, "currency")
    leverage = _integer(_value(account, "leverage"))
    missing = [name for name in ("balance", "equity", "margin_used", "margin_free") if fields[name] is None]
    if not isinstance(currency, str) or not currency.strip():
        missing.append("account_currency")
        currency = None
    invalid = any(
        fields[name] is not None and fields[name] < 0
        for name in ("margin_used", "margin_free")
    )
    warnings = ["ACCOUNT_SOURCE_UNAVAILABLE"] if account is None else []
    quality = "INVALID" if invalid or account is None else ("PARTIAL" if missing else "VALID")
    payload = {"currency": currency, **fields, "leverage": leverage}
    envelope = _envelope(
        "AccountSnapshot", payload, source=source, source_api="account_info",
        broker=broker, server=server, account_scope=account_scope,
        observed_at=observed_at, received_at=received_at, source_time=None,
        freshness_status=freshness_status, quality_status=quality,
        missing_fields=missing, warnings=warnings,
    )
    return AccountSnapshot(envelope, currency, **fields, leverage=leverage)


def build_instrument_risk_snapshot(
    info: Any,
    *,
    symbol: str,
    source: str,
    broker: str | None,
    server: str | None,
    account_scope: str,
    observed_at: str | datetime | None = None,
    received_at: str | datetime | None = None,
    freshness_status: str = "UNKNOWN",
    tick_value_currency: str | None = None,
    tick_value_unit: str | None = None,
) -> InstrumentRiskSnapshot:
    decimal_fields = {
        "point": "point",
        "trade_tick_size": "trade_tick_size",
        "trade_tick_value_raw": "trade_tick_value",
        "trade_tick_value_profit": "trade_tick_value_profit",
        "trade_tick_value_loss": "trade_tick_value_loss",
        "contract_size": "trade_contract_size",
        "volume_min": "volume_min",
        "volume_max": "volume_max",
        "volume_step": "volume_step",
    }
    values = {target: _decimal(_value(info, field)) for target, field in decimal_fields.items()}
    required = ("trade_tick_size", "volume_min", "volume_max", "volume_step", "contract_size")
    missing = [name for name in required if values[name] is None]
    if not isinstance(symbol, str) or not symbol.strip():
        missing.append("symbol")
    if values["trade_tick_value_loss"] is None:
        missing.append("trade_tick_value_loss")
    if values["trade_tick_value_profit"] is None:
        missing.append("trade_tick_value_profit")
    if not isinstance(tick_value_currency, str) or not tick_value_currency.strip():
        missing.append("tick_value_currency")
        tick_value_currency = None
    if not isinstance(tick_value_unit, str) or not tick_value_unit.strip():
        missing.append("tick_value_unit")
        tick_value_unit = None
    currencies = {
        "currency_base": _value(info, "currency_base"),
        "currency_profit": _value(info, "currency_profit"),
        "currency_margin": _value(info, "currency_margin"),
    }
    missing.extend(name for name, value in currencies.items() if not isinstance(value, str) or not value.strip())
    digits = _integer(_value(info, "digits"))
    trade_mode = _integer(_value(info, "trade_mode"))
    trade_calc_mode = _integer(_value(info, "trade_calc_mode"))
    if digits is None:
        missing.append("digits")
    invalid = any(value is not None and value <= 0 for name, value in values.items()
                  if name in ("trade_tick_size", "contract_size", "volume_min", "volume_max", "volume_step"))
    invalid = invalid or any(
        values[name] is not None and values[name] <= 0
        for name in ("trade_tick_value_profit", "trade_tick_value_loss")
    )
    if values["volume_min"] is not None and values["volume_max"] is not None:
        invalid = invalid or values["volume_min"] > values["volume_max"]
    warnings = ["INSTRUMENT_SOURCE_UNAVAILABLE"] if info is None else []
    quality = "INVALID" if invalid or info is None else ("PARTIAL" if missing else "VALID")
    payload = {"symbol": symbol, **values, **currencies,
               "tick_value_currency": tick_value_currency,
               "tick_value_unit": tick_value_unit, "digits": digits,
               "trade_mode": trade_mode, "trade_calc_mode": trade_calc_mode}
    envelope = _envelope(
        "InstrumentRiskSnapshot", payload, source=source, source_api="symbol_info",
        broker=broker, server=server, account_scope=account_scope,
        observed_at=observed_at, received_at=received_at, source_time=None,
        freshness_status=freshness_status, quality_status=quality,
        missing_fields=missing, warnings=warnings,
    )
    return InstrumentRiskSnapshot(
        envelope, symbol=symbol, **currencies, **values,
        tick_value_currency=tick_value_currency, tick_value_unit=tick_value_unit,
        digits=digits, trade_mode=trade_mode, trade_calc_mode=trade_calc_mode,
    )


def _position_time(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return _iso_utc(value)
    if isinstance(value, bool):
        return None
    try:
        return datetime.fromtimestamp(int(value), tz=timezone.utc).isoformat()
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def build_open_position_snapshot(
    positions: Iterable[Any] | None,
    *,
    buy_type: int,
    sell_type: int,
    source: str,
    broker: str | None,
    server: str | None,
    account_scope: str,
    observed_at: str | datetime | None = None,
    received_at: str | datetime | None = None,
    freshness_status: str = "UNKNOWN",
) -> OpenPositionExposureSnapshot:
    if positions is None:
        query_status, coverage, normalized = "ERROR", "PARTIAL", ()
        missing = ("positions_query",)
        warnings = ("POSITIONS_QUERY_RETURNED_NONE",)
    else:
        query_status, coverage, normalized = "SUCCESS", "COMPLETE", ()
        missing, warnings = (), ()
        built = []
        for item in positions:
            item_missing = []
            ticket = _value(item, "ticket")
            symbol = _value(item, "symbol")
            raw_type = _integer(_value(item, "type"))
            side = "LONG" if raw_type == buy_type else "SHORT" if raw_type == sell_type else None
            if ticket is None:
                item_missing.append("ticket")
            if not isinstance(symbol, str) or not symbol:
                item_missing.append("symbol")
            if side is None:
                item_missing.append("side")
            stop_raw = _decimal(_value(item, "sl"))
            take_profit_raw = _decimal(_value(item, "tp"))
            stop_status = (
                "UNKNOWN" if not isinstance(item, Mapping) and not hasattr(item, "sl")
                else "NOT_SET" if stop_raw == 0
                else "SET" if stop_raw is not None
                else "UNKNOWN"
            )
            take_profit_status = (
                "UNKNOWN" if not isinstance(item, Mapping) and not hasattr(item, "tp")
                else "NOT_SET" if take_profit_raw == 0
                else "SET" if take_profit_raw is not None
                else "UNKNOWN"
            )
            numeric = {
                "volume": _decimal(_value(item, "volume")),
                "price_open": _decimal(_value(item, "price_open")),
                "price_current": _decimal(_value(item, "price_current")),
                "stop_loss_raw": stop_raw,
                "stop_loss": stop_raw if stop_status == "SET" else None,
                "stop_loss_status": stop_status,
                "take_profit_raw": take_profit_raw,
                "take_profit": take_profit_raw if take_profit_status == "SET" else None,
                "take_profit_status": take_profit_status,
                "profit": _decimal(_value(item, "profit")),
                "swap": _decimal(_value(item, "swap")),
            }
            for name in ("volume", "price_open"):
                if numeric[name] is None:
                    item_missing.append(name)
            built.append(OpenPosition(
                ticket=str(ticket) if ticket is not None else None,
                symbol=symbol if isinstance(symbol, str) else None,
                side=side, **numeric,
                time_opened=_position_time(_value(item, "time")),
                time_updated=_position_time(_value(item, "time_update")),
                missing_fields=tuple(sorted(item_missing)),
            ))
        normalized = tuple(built)
        if any(position.missing_fields for position in normalized):
            coverage = "PARTIAL"
            warnings = ("ONE_OR_MORE_POSITIONS_INCOMPLETE",)
    payload = {
        "query_status": query_status,
        "coverage": coverage,
        "positions": [asdict(position) for position in normalized],
    }
    envelope = _envelope(
        "OpenPositionExposureSnapshot", payload, source=source, source_api="positions_get",
        broker=broker, server=server, account_scope=account_scope,
        observed_at=observed_at, received_at=received_at, source_time=None,
        freshness_status=freshness_status,
        quality_status="INVALID" if query_status == "ERROR" else ("PARTIAL" if coverage == "PARTIAL" else "VALID"),
        missing_fields=missing, warnings=warnings,
    )
    return OpenPositionExposureSnapshot(
        envelope, query_status, coverage,
        len(normalized) if query_status == "SUCCESS" else None, normalized,
    )
