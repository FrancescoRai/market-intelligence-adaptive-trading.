"""Fail-closed runtime input preflight before context construction."""
from __future__ import annotations
import math
import pandas as pd


def inspect_bar_timestamps(values):
    """Report invalid and timezone-naive bar timestamps before UTC coercion."""
    issues=[]
    for index,value in enumerate(values):
        try:
            stamp=pd.Timestamp(value)
        except (TypeError,ValueError,OverflowError):
            issues.append("INVALID_TIMESTAMP:"+str(index))
            continue
        if pd.isna(stamp):
            issues.append("INVALID_TIMESTAMP:"+str(index))
        elif stamp.tzinfo is None or stamp.utcoffset() is None:
            issues.append("TIMEZONE_MISSING:"+str(index))
    return issues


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
    raw_time_issues=inspect_bar_timestamps(f["time"].tolist())
    if any(item.startswith("TIMEZONE_MISSING:") for item in raw_time_issues):
     issues.append("TIMEZONE_MISSING")
    if any(item.startswith("INVALID_TIMESTAMP:") for item in raw_time_issues):
     issues.append("INVALID_TIMESTAMPS")
    t=pd.to_datetime(f["time"],utc=True,errors="coerce")
    if t.isna().any() and "INVALID_TIMESTAMPS" not in issues:issues.append("INVALID_TIMESTAMPS")
    if t.duplicated().any():issues.append("DUPLICATE_TIMESTAMPS")
    if not t.is_monotonic_increasing:issues.append("TIME_NOT_SORTED")
    if (t>cut).any():issues.append("FUTURE_ROWS_PRESENT")
    numeric={}
    for col in ("open","high","low","close"):
     if f[col].map(lambda x:isinstance(x,bool)).any():issues.append("BOOLEAN_PRICE:"+col)
     vals=pd.to_numeric(f[col],errors="coerce")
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
