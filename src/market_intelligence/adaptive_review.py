"""A-311 descriptive outcome grouping without cross-group inference."""
from collections import defaultdict
from .outcome_metrics import calculate_metrics
def aggregate_by_dimension(observations:list[dict],dimension:str)->dict:
 if not isinstance(dimension,str) or not dimension.strip():raise ValueError("dimension required")
 groups=defaultdict(list);missing=0
 for o in observations:
  if not isinstance(o,dict) or dimension not in o or o[dimension] is None:missing+=1;continue
  groups[str(o[dimension])].append(o)
 return {"schema_version":"adaptive-review/0.1.0","dimension":dimension,"group_count":len(groups),"missing_dimension_count":missing,"groups":[{"key":k,"metrics":calculate_metrics(v)} for k,v in sorted(groups.items())],"status":"AVAILABLE" if groups else "EMPTY","limitations":["Groups are descriptive; confounding and sample selection are not controlled.","No ranking or automated model/parameter selection."]}
