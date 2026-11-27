"""A-324 fail-closed quality veto over integrated context and downstream packet."""
from __future__ import annotations
def evaluate_data_quality_veto(context:dict,*,required_timeframes:tuple[str,...]|None=None):
 blockers=[];warnings=[]
 if not isinstance(context,dict):return {"status":"BLOCKED","blockers":["CONTEXT_NOT_OBJECT"],"execution_authorized":False}
 quality=context.get("quality",{});continuity=context.get("continuity",{});tfs=context.get("timeframes",{})
 if not isinstance(tfs,dict) or not tfs:blockers.append("TIMEFRAME_CONTEXT_EMPTY")
 expected=list(required_timeframes or sorted(tfs))
 for tf in expected:
  if tf not in tfs:blockers.append("TIMEFRAME_MISSING:"+tf)
  q=quality.get(tf)
  if not isinstance(q,dict) or q.get("accepted") is not True:blockers.append("QUALITY_NOT_ACCEPTED:"+tf)
  c=continuity.get(tf)
  if isinstance(c,dict):
   status=c.get("status")
   if status not in {"PASS","OK","CONTINUOUS","AVAILABLE"}:warnings.append("CONTINUITY_REQUIRES_REVIEW:"+tf)
  row=tfs.get(tf,{})
  if not row.get("latest_available_bar"):blockers.append("AVAILABLE_BAR_MISSING:"+tf)
 if context.get("status")!="AVAILABLE":blockers.append("CONTEXT_NOT_AVAILABLE")
 if context.get("execution_authorized") is True:blockers.append("CONTEXT_EXECUTION_FLAG_UNSAFE")
 return {"schema_version":"data-quality-veto/0.1.0","instrument":context.get("instrument"),"as_of":context.get("as_of"),"required_timeframes":expected,"status":"BLOCKED" if blockers else "PASS_WITH_WARNINGS" if warnings else "PASS","blockers":sorted(set(blockers)),"warnings":sorted(set(warnings)),"execution_authorized":False,"order_submission_allowed":False,"limitations":["This gate relies on upstream reports and does not independently inspect feed freshness or broker state.","Continuity warnings require human/configuration review; PASS does not certify predictive quality."]}
