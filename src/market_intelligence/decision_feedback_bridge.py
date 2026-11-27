from __future__ import annotations
import hashlib,json

def compile_feedback_bridge(decisions,outcomes,*,as_of):
 cutoff=str(as_of); by={str(x.get('decision_id')):x for x in outcomes if isinstance(x,dict) and str(x.get('as_of',''))<=cutoff}
 rows=[]
 for d in decisions:
  if not isinstance(d,dict) or str(d.get('decision_at',''))>cutoff:continue
  oid=str(d.get('decision_id','')); o=by.get(oid)
  rows.append({'decision_id':oid,'decision_type':d.get('decision_type'),'direction':d.get('direction'),'outcome':o,'status':'LINKED' if o else 'OUTCOME_PENDING'})
 payload={'schema_version':'decision-feedback-bridge/0.1.0','as_of':cutoff,'records':rows,'linked':sum(x['status']=='LINKED' for x in rows),'pending':sum(x['status']=='OUTCOME_PENDING' for x in rows),'read_only':True,'learning_enabled':False,'execution_authorized':False}
 payload['hash']=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest();return payload
