"""Read-only MT5 risk snapshot acquisition bridge. Never sizes or executes trades."""
from __future__ import annotations
from dataclasses import asdict
from decimal import Decimal
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from .settings import settings

def _serialize(value):
 if hasattr(value,"__dataclass_fields__"): return _serialize(asdict(value))
 if isinstance(value,tuple): return [_serialize(x) for x in value]
 if isinstance(value,dict): return {k:_serialize(v) for k,v in value.items()}
 if isinstance(value,list): return [_serialize(x) for x in value]
 if isinstance(value,Decimal): return str(value)
 if hasattr(value,"isoformat"): return value.isoformat()
 return value

def acquire_risk_snapshots(*,symbol,account_scope,terminal_path=None,tick_value_metadata_by_symbol=None,root=None):
 """Acquire immutable account/instrument/open-position snapshots; fail closed."""
 observed=datetime.now(timezone.utc).isoformat()
 out={"schema_version":"runtime-risk-snapshot-bridge/0.2.0","instrument":symbol,"account_scope":account_scope,"observed_at":observed,"status":"BLOCKED","reason_codes":[],"execution_authorized":False,"order_submission_allowed":False}
 if not isinstance(symbol,str) or not symbol.strip() or not isinstance(account_scope,str) or not account_scope.strip():
  out["reason_codes"]=["SYMBOL_OR_ACCOUNT_SCOPE_INVALID"];return out
 try:
  from .mt5_adapter import MT5Adapter
  adapter=MT5Adapter(terminal_path or settings.mt5_terminal_path); adapter.connect()
  try: account,instruments,exposure=adapter.read_risk_snapshots(symbol,account_scope=account_scope,tick_value_metadata_by_symbol=tick_value_metadata_by_symbol)
  finally: adapter.close()
  payload={"account":_serialize(account),"instruments":_serialize(instruments),"exposure":_serialize(exposure)}
  canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
  payload_hash=hashlib.sha256(canonical.encode()).hexdigest()
  target=Path(root) if root else settings.data_dir/"risk_snapshots"/symbol.upper()
  target.mkdir(parents=True,exist_ok=True); file=target/(payload_hash+".json")
  encoded=json.dumps({"snapshot_hash":payload_hash,**payload},sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\\n"
  if file.exists() and file.read_text(encoding="utf-8")!=encoded: raise RuntimeError("immutable snapshot collision")
  if not file.exists():
   tmp=file.with_suffix(".tmp");tmp.write_text(encoded,encoding="utf-8");tmp.replace(file)
  out.update(status="SNAPSHOTS_CAPTURED_REVIEW_ONLY",snapshot_hash=payload_hash,path=str(file),account_snapshot=payload["account"],instrument_snapshots=payload["instruments"],open_positions_snapshot=payload["exposure"])
 except Exception as exc:
  out["reason_codes"].append("SNAPSHOT_ACQUISITION_FAILED");out["error_type"]=type(exc).__name__
 return out
