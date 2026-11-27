from __future__ import annotations

def build_decision_traceability_index(records,*,cutoff):
 index={};skipped=0
 for d in records:
  if not isinstance(d,dict) or str(d.get('decision_at',''))>str(cutoff):skipped+=1;continue
  did=d.get('decision_id')
  for ref in d.get('evidence_refs',[]) or []:
   if not isinstance(ref,dict):continue
   key=str(ref.get('source_id') or ref.get('methodology') or 'UNSPECIFIED')
   index.setdefault(key,[]).append({'decision_id':did,'ref_id':ref.get('ref_id'),'methodology':ref.get('methodology'),'available_at':ref.get('available_at')})
 return {'schema_version':'decision-traceability-index/0.1.0','cutoff':str(cutoff),'sources':index,'skipped_records':skipped,'causal_claims':False}
