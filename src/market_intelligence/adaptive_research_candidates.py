def compile_adaptive_research_candidates(metrics,*,minimum_samples=30):
 out=[]
 for m in metrics:
  if not isinstance(m,dict):continue
  n=m.get('sample_count',0);v=m.get('alignment_rate')
  if isinstance(n,int) and n>=minimum_samples and isinstance(v,(int,float)) and 0<=v<=1:out.append({'segment':m.get('segment'),'sample_count':n,'alignment_rate':v,'candidate_action':'RESEARCH_REVIEW','source_metric':m.get('metric_id')})
 out.sort(key=lambda x:(-x['sample_count'],str(x.get('segment'))));return {'schema_version':'adaptive-research-candidates/0.1.0','minimum_samples':minimum_samples,'candidates':out,'automatic_adaptation':False,'model_parameters_changed':False,'trading_authorized':False}
