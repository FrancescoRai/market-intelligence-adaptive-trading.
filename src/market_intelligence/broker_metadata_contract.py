"""Broker/instrument contract metadata validation; review-only."""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from datetime import datetime

@dataclass(frozen=True)
class BrokerMetadataReview:
    status:str
    reason_codes:tuple[str,...]
    broker:str
    server:str
    symbol:str
    tick_size:Decimal|None
    contract_size:Decimal|None
    volume_min:Decimal|None
    volume_max:Decimal|None
    volume_step:Decimal|None
    margin_model:str|None
    trading_mode:str|None
    metadata_snapshot_id:str
    execution_authorized:bool=False

def _d(v):
 if isinstance(v,bool) or v is None:return None
 try:x=Decimal(str(v))
 except (InvalidOperation,TypeError,ValueError):return None
 return x if x.is_finite() else None

def validate_broker_metadata(*,broker,server,symbol,tick_size,contract_size,volume_min,volume_max,volume_step,margin_model,trading_mode,metadata_snapshot_id,observed_at,decision_at,maximum_age_seconds=300):
 reasons=[]
 if not all(isinstance(x,str) and x.strip() for x in (broker,server,symbol,margin_model,trading_mode,metadata_snapshot_id)):reasons.append("BROKER_METADATA_IDENTITY_INCOMPLETE")
 vals={k:_d(v) for k,v in {"tick_size":tick_size,"contract_size":contract_size,"volume_min":volume_min,"volume_max":volume_max,"volume_step":volume_step}.items()}
 for k,v in vals.items():
  if v is None or v<=0:reasons.append("BROKER_METADATA_"+k.upper()+"_INVALID")
 if vals["volume_min"] is not None and vals["volume_max"] is not None and vals["volume_min"]>vals["volume_max"]:reasons.append("BROKER_METADATA_VOLUME_RANGE_INVALID")
 if vals["volume_min"] is not None and vals["volume_max"] is not None and vals["volume_step"] is not None and vals["volume_step"]>0 and vals["volume_max"]>=vals["volume_min"]:
  grid=(vals["volume_max"]-vals["volume_min"])/vals["volume_step"]
  if grid!=grid.to_integral_value():reasons.append("BROKER_METADATA_VOLUME_GRID_NONINTEGRAL")
 try:
  obs=datetime.fromisoformat(observed_at.replace("Z","+00:00"));dec=datetime.fromisoformat(decision_at.replace("Z","+00:00"))
  if obs.tzinfo is None or dec.tzinfo is None:raise ValueError
  age=(dec-obs).total_seconds()
  if age<0 or age>maximum_age_seconds:reasons.append("BROKER_METADATA_STALE_OR_FUTURE")
 except Exception:reasons.append("BROKER_METADATA_TIMESTAMP_INVALID")
 return BrokerMetadataReview("BLOCKED" if reasons else "PASS_FOR_RISK_REVIEW",tuple(sorted(set(reasons))),broker or "",server or "",symbol or "",vals["tick_size"],vals["contract_size"],vals["volume_min"],vals["volume_max"],vals["volume_step"],margin_model,trading_mode,metadata_snapshot_id or "")
