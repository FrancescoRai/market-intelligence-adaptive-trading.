"""Chronological outcome splits; no randomization or model tuning performed."""
from datetime import datetime
import math
class ValidationSplitError(ValueError):pass
def chronological_split(records,*,train_fraction=.6,validation_fraction=.2):
 if not isinstance(records,list) or len(records)<3:raise ValidationSplitError("at least three records required")
 if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (train_fraction,validation_fraction)):raise ValidationSplitError("fractions must be finite numeric values")
 if not (0<train_fraction<1 and 0<validation_fraction<1 and train_fraction+validation_fraction<1):raise ValidationSplitError("fractions must form three positive chronological splits")
 rows=[]
 for r in records:
  if not isinstance(r,dict) or r.get("status")!="CLOSED":raise ValidationSplitError("only CLOSED outcomes accepted")
  if not isinstance(r.get("closed_at"),str):raise ValidationSplitError("closed_at required")
  try:d=datetime.fromisoformat(r["closed_at"].replace("Z","+00:00"))
  except ValueError as e:raise ValidationSplitError("invalid closed_at") from e
  if d.tzinfo is None:raise ValidationSplitError("timezone required")
  rows.append((d,r))
 rows.sort(key=lambda x:x[0])
 if any(rows[i][0]>=rows[i+1][0] for i in range(len(rows)-1)):raise ValidationSplitError("timestamps must be unique")
 n=len(rows);a=int(n*train_fraction);b=int(n*(train_fraction+validation_fraction))
 if a<1 or b<=a or b>=n:raise ValidationSplitError("split would create empty partition")
 return {"train":[x[1] for x in rows[:a]],"validation":[x[1] for x in rows[a:b]],"test":[x[1] for x in rows[b:]],"chronological":True,"randomized":False,"tuning_performed":False}
