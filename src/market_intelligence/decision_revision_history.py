from __future__ import annotations

def compare_decision_revisions(revisions):
 rows=[]; ordered=sorted((r for r in revisions if isinstance(r,dict)),key=lambda r:str(r.get('revision_at','')))
 for i,r in enumerate(ordered):
  prior=ordered[i-1] if i else None; changed=[]
  if prior:
   for k in sorted(set(prior)|set(r)):
    if prior.get(k)!=r.get(k):changed.append(k)
  rows.append({'revision_id':r.get('revision_id'),'decision_id':r.get('decision_id'),'revision_at':r.get('revision_at'),'changed_fields':changed,'reason':r.get('revision_reason'),'initial':prior is None})
 return {'schema_version':'decision-revision-history/0.1.0','records':rows,'immutable_history_required':True}
