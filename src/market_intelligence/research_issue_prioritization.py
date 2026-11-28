"""Deterministic, bounded prioritization of unresolved research issues."""
from __future__ import annotations
import math

def prioritize_research_issues(issues):
    weights={"CRITICAL":4,"HIGH":3,"MEDIUM":2,"LOW":1}
    out=[];seen=set()
    for row in issues or []:
        if not isinstance(row,dict):continue
        issue_id=row.get("issue_id")
        if not isinstance(issue_id,str) or not issue_id.strip():continue
        if issue_id in seen:continue
        seen.add(issue_id)
        severity=weights.get(row.get("severity"),1)
        raw=row.get("recurrence",0)
        try: recurrence=float(raw)
        except (TypeError,ValueError,OverflowError):recurrence=0
        if not math.isfinite(recurrence):recurrence=0
        recurrence=max(0,min(5,int(recurrence)))
        blocker=1 if row.get("blocks_gate") is True else 0
        out.append({**row,"recurrence":recurrence,"priority_score":severity*10+recurrence*2+blocker*15})
    out.sort(key=lambda row:(-row["priority_score"],str(row["issue_id"])))
    return {"schema_version":"research-issue-priority/0.2.0","items":out,"prioritized_not_auto_resolved":True,"execution_authorized":False}
