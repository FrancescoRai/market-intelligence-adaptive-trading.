"""Fail-closed runtime input preflight before context construction."""
from __future__ import annotations
import math
import pandas as pd
def inspect_runtime_bars(frames,*,as_of,required_timeframes):
 blockers=[];details={};cut=pd.Timestamp(as_of)
 if cut.tzinfo is None:blockers.append("CUTOFF_TIMEZONE_REQUIRED")
 for tf in required_timeframes:
  f=frames.get(tf)
  issues=[]
  if not isinstance(f,pd.DataFrame) or f.empty:issues.append("FRAME_EMPTY_OR_MISSING")
  else:
   required={"time","open","high","low","close"}
   missing=required-set(f.columns)
   if missing:issues.append("MISSING_COLUMNS:"+",".join(sorted(missing)))
   else:
    t=pd.to_datetime(f["time"],utc=True,errors="coerce")
    if t.isna().any():issues.append("INVALID_TIMESTAMPS")
    if t.duplicated().any():issues.append("DUPLICATE_TIMESTAMPS")
    if not t.is_monotonic_increasing:issues.append("TIME_NOT_SORTED")
    if (t>cut).any():issues.append("FUTURE_ROWS_PRESENT")
    for col in ("open","high","low","close"):
     vals=pd.to_numeric(f[col],errors="coerce")
     if vals.isna().any() or not vals.map(lambda x:math.isfinite(float(x))).all():issues.append("NONFINITE:"+col)
    try:
     o=pd.to_numeric(f["open"]);h=pd.to_numeric(f["high"]);l=pd.to_numeric(f["low"]);c=pd.to_numeric(f["close"])
     if ((h<l)|(h<o)|(h<c)|(l>o)|(l>c)).any():issues.append("OHLC_GEOMETRY_INVALID")
     if (o<=0).any() or (h<=0).any() or (l<=0).any() or (c<=0).any():issues.append("NONPOSITIVE_PRICE")
    except Exception:issues.append("OHLC_CHECK_FAILED")
  details[tf]={"status":"BLOCKED" if issues else "PASS","issues":sorted(set(issues))}
  blockers.extend(tf+":"+x for x in issues)
 return {"schema_version":"runtime-input-preflight/0.1.0","status":"BLOCKED" if blockers else "PASS","blockers":sorted(set(blockers)),"timeframes":details,"execution_authorized":False}
