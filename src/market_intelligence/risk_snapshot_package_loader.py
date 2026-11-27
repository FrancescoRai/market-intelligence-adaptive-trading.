"""Typed reconstruction of persisted risk snapshots; no policy/proposal inference."""
from __future__ import annotations
from decimal import Decimal
from pathlib import Path
import json

def _decimal(v):
    if v is None: return None
    if isinstance(v,bool): raise ValueError("boolean is not decimal")
    d=Decimal(str(v))
    if not d.is_finite(): raise ValueError("nonfinite decimal")
    return d

def _tuple(v):
    if v is None: return ()
    if not isinstance(v,list): raise ValueError("tuple field must be a JSON array")
    return tuple(v)

def _envelope(d):
    from .risk_snapshots import SnapshotEnvelope
    required=("schema_name","schema_version","snapshot_id","source","source_api","account_scope","observed_at","received_at","freshness_status","quality_status")
    if not isinstance(d,dict) or any(k not in d for k in required): raise ValueError("snapshot envelope incomplete")
    return SnapshotEnvelope(**{k:d[k] for k in required},broker=d.get("broker"),server=d.get("server"),source_time=d.get("source_time"),missing_fields=_tuple(d.get("missing_fields")),warnings=_tuple(d.get("warnings")),normalizer_version=d.get("normalizer_version","1"))

def _account(d):
    from .risk_snapshots import AccountSnapshot
    return AccountSnapshot(_envelope(d["envelope"]),d.get("account_currency"),_decimal(d.get("balance")),_decimal(d.get("equity")),_decimal(d.get("margin_used")),_decimal(d.get("margin_free")),_decimal(d.get("margin_level_percent")),d.get("leverage"))

def _instrument(d):
    from .risk_snapshots import InstrumentRiskSnapshot
    fields=("point","trade_tick_size","trade_tick_value_raw","trade_tick_value_profit","trade_tick_value_loss","contract_size","volume_min","volume_max","volume_step")
    values={k:_decimal(d.get(k)) for k in fields}
    return InstrumentRiskSnapshot(_envelope(d["envelope"]),d["symbol"],d.get("currency_base"),d.get("currency_profit"),d.get("currency_margin"),values["point"],d.get("digits"),values["trade_tick_size"],values["trade_tick_value_raw"],values["trade_tick_value_profit"],values["trade_tick_value_loss"],d.get("tick_value_currency"),d.get("tick_value_unit"),values["contract_size"],values["volume_min"],values["volume_max"],values["volume_step"],d.get("trade_mode"),d.get("trade_calc_mode"))

def _exposure(d):
    from .risk_snapshots import OpenPosition,OpenPositionExposureSnapshot
    positions=[]
    for p in d.get("positions",[]):
        positions.append(OpenPosition(ticket=p.get("ticket"),symbol=p.get("symbol"),side=p.get("side"),volume=_decimal(p.get("volume")),price_open=_decimal(p.get("price_open")),price_current=_decimal(p.get("price_current")),stop_loss_raw=_decimal(p.get("stop_loss_raw")),stop_loss=_decimal(p.get("stop_loss")),stop_loss_status=p.get("stop_loss_status","UNKNOWN"),take_profit_raw=_decimal(p.get("take_profit_raw")),take_profit=_decimal(p.get("take_profit")),take_profit_status=p.get("take_profit_status","UNKNOWN"),profit=_decimal(p.get("profit")),swap=_decimal(p.get("swap")),time_opened=p.get("time_opened"),time_updated=p.get("time_updated"),missing_fields=_tuple(p.get("missing_fields"))))
    return OpenPositionExposureSnapshot(_envelope(d["envelope"]),d.get("query_status","UNKNOWN"),d.get("coverage","UNKNOWN"),d.get("positions_count"),tuple(positions))

def load_verified_risk_snapshot(path, *, expected_account_scope=None, expected_symbol=None):
    """Hash-check and reconstruct typed snapshots. Return blocked results, not partial objects."""
    from .risk_snapshot_integrity_audit import verify_risk_snapshot_file
    audit=verify_risk_snapshot_file(path)
    base={"status":"BLOCKED","reason_codes":[],"execution_authorized":False,"order_submission_allowed":False,"path":str(path)}
    if audit["status"]!="VALID": return {**base,"reason_codes":audit["reason_codes"],"integrity_audit":audit}
    try:
        data=json.loads(Path(path).read_text(encoding="utf-8"))
        account=_account(data["account"])
        instruments=data["instruments"]
        if not isinstance(instruments,list) or not instruments: raise ValueError("instrument snapshot list missing/empty")
        typed_instruments=tuple(_instrument(x) for x in instruments)
        exposure=_exposure(data["exposure"])
        scope=account.envelope.account_scope
        if expected_account_scope is not None and scope!=expected_account_scope: raise ValueError("account scope mismatch")
        if any(x.envelope.account_scope!=scope for x in typed_instruments) or exposure.envelope.account_scope!=scope: raise ValueError("snapshot account-scope inconsistency")
        if any(x.envelope.broker!=account.envelope.broker or x.envelope.server!=account.envelope.server for x in typed_instruments) or exposure.envelope.broker!=account.envelope.broker or exposure.envelope.server!=account.envelope.server: raise ValueError("broker/server identity mismatch")
        if expected_symbol is not None and not any(x.symbol.upper()==expected_symbol.upper() for x in typed_instruments): raise ValueError("requested instrument absent")
        return {**base,"status":"SNAPSHOTS_RECONSTRUCTED_REVIEW_ONLY","reason_codes":[],"account":account,"instruments":typed_instruments,"exposure_snapshot":exposure,"snapshot_hash":audit["snapshot_hash"],"integrity_audit":audit,"limitations":["Reconstruction is not a risk review; policy and proposal must be supplied separately.","UNKNOWN or STALE freshness/quality remains unchanged and downstream gates must reject it.","No execution or order submission is authorized."]}
    except Exception as exc:
        return {**base,"reason_codes":["SNAPSHOT_RECONSTRUCTION_OR_IDENTITY_FAILURE"],"error_type":type(exc).__name__,"integrity_audit":audit}
