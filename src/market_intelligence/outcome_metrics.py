"""A-309 descriptive metrics from explicitly supplied closed observations."""
import math
def _finite(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def calculate_metrics(observations:list[dict])->dict:
 if not isinstance(observations,list):raise ValueError("observations must be a list")
 valid=[];invalid=[]
 for i,o in enumerate(observations):
  if not isinstance(o,dict) or o.get("status")!="CLOSED" or not _finite(o.get("net_r")):invalid.append({"index":i,"reason":"NOT_CLOSED_OR_INVALID_NET_R"});continue
  valid.append(float(o["net_r"]))
 n=len(valid);wins=[x for x in valid if x>0];losses=[x for x in valid if x<0];zero=n-len(wins)-len(losses);gp=sum(wins);gl=abs(sum(losses));cum=peak=dd=0.0
 for x in valid:cum+=x;peak=max(peak,cum);dd=max(dd,peak-cum)
 return {"schema_version":"outcome-metrics/0.1.0","status":"AVAILABLE" if n else "EMPTY","sample_count":n,"excluded_count":len(invalid),"wins":len(wins),"losses":len(losses),"zero":zero,"win_rate":len(wins)/n if n else None,"mean_net_r":sum(valid)/n if n else None,"expectancy_net_r":sum(valid)/n if n else None,"profit_factor_r":gp/gl if gl else (None if gp==0 else "UNDEFINED_NO_LOSSES"),"max_drawdown_r_sequence":dd,"observations":valid,"excluded":invalid,"limitations":["Only supplied CLOSED net-R observations are used; completeness and reconciliation are not verified.","Metrics are descriptive, not evidence of predictive edge or future performance."]}
