from __future__ import annotations

def market_condition_watchlist(observations,*,minimum_repeats=2):
 counts={};latest={}
 for o in observations:
  if not isinstance(o,dict):continue
  ts=str(o.get('observed_at',''))
  for flag in o.get('flags',[]) or []:
   if not isinstance(flag,str):continue
   counts[flag]=counts.get(flag,0)+1;latest[flag]=max(latest.get(flag,''),ts)
 return {'schema_version':'market-condition-watchlist/0.1.0','conditions':[{'flag':k,'repeat_count':v,'last_seen':latest[k],'persistent':v>=minimum_repeats} for k,v in sorted(counts.items())],'threshold':minimum_repeats,'action_automatically_taken':False}
