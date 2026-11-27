from __future__ import annotations

def compare_scenario_alternatives(scenarios):
 rows=[]
 for s in scenarios:
  if not isinstance(s,dict):continue
  score=s.get('ranking_score'); valid=isinstance(score,(int,float)) and not isinstance(score,bool) and 0<=score<=100
  rows.append({'scenario_id':s.get('scenario_id'),'direction':s.get('direction'),'timeframe':s.get('timeframe'),'score':score if valid else None,'score_valid':valid,'lifecycle':s.get('lifecycle'),'reason_codes':list(s.get('reason_codes') or [])})
 rows.sort(key=lambda x:(x['score'] is None,-(x['score'] or 0),str(x.get('scenario_id'))))
 for i,x in enumerate(rows,1):x['ordinal']=i
 return {'schema_version':'scenario-alternative-comparison/0.1.0','alternatives':rows,'winner_not_selected_automatically':True}
