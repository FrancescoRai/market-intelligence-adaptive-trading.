def aggregate_pattern_observations(observations,*,cutoff):
 g={}
 for o in observations:
  if not isinstance(o,dict) or str(o.get('observed_at',''))>str(cutoff):continue
  tag=o.get('pattern_tag')
  if not isinstance(tag,str) or not tag.strip():continue
  a=g.setdefault(tag,{'count':0,'examples':[],'last_seen':''});a['count']+=1;a['last_seen']=max(a['last_seen'],str(o.get('observed_at','')))
  if len(a['examples'])<5:a['examples'].append(o.get('observation_id'))
 return {'schema_version':'recurring-pattern-registry/0.1.0','cutoff':str(cutoff),'patterns':[{'pattern_tag':k,**v} for k,v in sorted(g.items())],'candidate_patterns_not_validated':True}
