from __future__ import annotations
import hashlib,json

def record_evidence_degradation(items,*,as_of):
 incidents=[]
 for x in items:
  if not isinstance(x,dict):continue
  codes=[]
  if x.get('freshness') in ('STALE','EXPIRED'):codes.append('STALE_EVIDENCE')
  if x.get('quality') in ('INVALID','DEGRADED','LOW'):codes.append('QUALITY_DEGRADED')
  if x.get('available') is False:codes.append('SOURCE_UNAVAILABLE')
  if x.get('coverage') is not None and x.get('coverage')<1:codes.append('INCOMPLETE_COVERAGE')
  if codes:incidents.append({'source_id':x.get('source_id'),'family':x.get('source_family'),'instrument':x.get('instrument'),'timeframe':x.get('timeframe'),'reason_codes':codes,'as_of':str(as_of),'reported_only':True})
 p={'schema_version':'evidence-degradation-incidents/0.1.0','as_of':str(as_of),'incidents':incidents,'count':len(incidents),'automatic_source_weighting':False}
 p['hash']=hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest();return p
