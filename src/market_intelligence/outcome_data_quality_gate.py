def assess_outcome_record_quality(records):
 rows=[]
 for r in records:
  if not isinstance(r,dict):continue
  issues=['MISSING_'+f.upper() for f in ('decision_id','observed_at','reference_price','observed_price','horizon') if r.get(f) is None]
  for f in ('reference_price','observed_price'):
   v=r.get(f)
   if v is not None and (not isinstance(v,(int,float)) or isinstance(v,bool) or v<=0):issues.append('INVALID_'+f.upper())
  rows.append({'decision_id':r.get('decision_id'),'quality':'PASS' if not issues else 'FAIL','issues':issues,'eligible_for_aggregation':not issues})
 return {'schema_version':'outcome-data-quality-gate/0.1.0','records':rows,'passed':sum(x['quality']=='PASS' for x in rows),'failed':sum(x['quality']=='FAIL' for x in rows),'gate_only_not_performance_validation':True}
