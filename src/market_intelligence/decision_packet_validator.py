"""Structural and safety validation for candidate decision packets."""
SCHEMA="decision-packet-validator/0.1.0"
REQUIRED=("instrument","as_of","data_quality","risk","scenarios","decision")
def validate_decision_packet(packet):
 errors=[];warnings=[]
 if not isinstance(packet,dict):return {"schema_version":SCHEMA,"valid":False,"errors":["packet must be object"],"execution_authorized":False}
 for k in REQUIRED:
  if k not in packet:errors.append("missing:"+k)
 if packet.get("decision") not in ("LONG","SHORT","NO_TRADE","WAIT","UNDECIDED"):errors.append("invalid decision enum")
 if packet.get("decision")=="NO_TRADE" and not packet.get("decision_reason"):errors.append("NO_TRADE requires decision_reason")
 if packet.get("data_quality") is not True:errors.append("data_quality gate not passed")
 risk=packet.get("risk")
 if not isinstance(risk,dict):errors.append("risk object required")
 elif risk.get("passed") is not True:errors.append("risk gate not passed")
 scenarios=packet.get("scenarios")
 if not isinstance(scenarios,list) or not scenarios:errors.append("scenarios must be nonempty list")
 if packet.get("probability") is not None:
  p=packet["probability"]
  if not isinstance(p,(int,float)) or isinstance(p,bool) or not 0<=p<=1:errors.append("probability must be numeric in [0,1]")
 if packet.get("execution_authorized") or packet.get("order_submission_allowed"):errors.append("execution flags forbidden in intelligence packet")
 return {"schema_version":SCHEMA,"valid":not errors,"errors":errors,"warnings":warnings,"execution_authorized":False,"order_submission_allowed":False}
