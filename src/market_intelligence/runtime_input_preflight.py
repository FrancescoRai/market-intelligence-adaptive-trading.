"""Fail-closed runtime input preflight before context construction."""
from __future__ import annotations
import math
import pandas as pd
def inspect_runtime_bars(frames,*,as_of,required_timeframes):
 blockers=[];details={}
 try:cut=pd.Timestamp(as_of)
 except Exception:return {"schema_version":"runtime-input-preflight/0.2.0","status":"BLOCKED","blockers":["INVALID_CUTOFF"],"timeframes":{},"execution_authorized":False}
 if cut.tzinfo is None:return {"schema_version":"runtime-input-preflight/0.2.0","status":"BLOCKED","blockers":["CUTOFF_TIMEZONE_REQUIRED"],"timeframes":{},"execution_authorized":False}
 cut=cut.tz_convert("UTC")
 for tf in required_timeframes:
  f=frames.get(tf);issues=[]
  if not isinstance(f,pd.DataFrame) or f.empty:issues.append("FRAME_EMPTY_OR_MISSING")
  else:
   missing={"time","open","high","low","close"}-set(f.columns)
   if missing:issues.append("MISSING_COLUMNS:"+",".join(sorted(missing)))
   else:
    t=pd.to_datetime(f["time"],utc=True,errors="coerce")
    if t.isna().any():issues.append("INVALID_TIMESTAMPS")
    if t.duplicated().any():issues.append("DUPLICATE_TIMESTAMPS")
    if not t.is_monotonic_increasing:issues.append("TIME_NOT_SORTED")
    if (t>cut).any():issues.append("FUTURE_ROWS_PRESENT")
    numeric={}
    for col in ("open","high","low","close"):
     \n     if f[col].map(lambda x:isinstance(x,bool)).any():issues.append("BOOLEAN_PRICE:"+col)\n     vals=pd.to_numeric(f[col],errors="coerce")
     numeric[col]=vals
     if vals.isna().any() or not vals.map(lambda x:math.isfinite(float(x))).all():issues.append("NONFINITE:"+col)
     if (vals<=0).any():issues.append("NONPOSITIVE_PRICE:"+col)
    try:
     o,h,l,c=(numeric[k] for k in ("open","high","low","close"))
     if ((h<l)|(h<o)|(h<c)|(l>o)|(l>c)).any():issues.append("OHLC_GEOMETRY_INVALID")
    except Exception:issues.append("OHLC_CHECK_FAILED")
  details[tf]={"status":"BLOCKED" if issues else "PASS","issues":sorted(set(issues))}
  blockers.extend(tf+":"+x for x in issues)
 return {"schema_version":"runtime-input-preflight/0.2.0","status":"BLOCKED" if blockers else "PASS","blockers":sorted(set(blockers)),"timeframes":details,"execution_authorized":False}
