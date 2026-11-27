from __future__ import annotations

def prioritize_research_issues(issues):
 weights={'CRITICAL':4,'HIGH':3,'MEDIUM':2,'LOW':1};out=[]
 for i in issues:
  if not isinstance(i,dict):continue
  sev=weights.get(i.get('severity'),1); recurrent=max(0,min(5,int(i.get('recurrence',0) or 0))); blocker=1 if i.get('blocks_gate') else 0
  out.append({**i,'priority_score':sev*10+recurrent*2+blocker*15})
 out.sort(key=lambda x:(-x['priority_score'],str(x.get('issue_id',''))))
 return {'schema_version':'research-issue-priority/0.1.0','items':out,'prioritized_not_auto_resolved':True}
