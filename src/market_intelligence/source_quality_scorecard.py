"""Transparent, non-probabilistic source quality scorecard."""
SCHEMA="source-quality-scorecard/0.1.0"
FIELDS=("provenance_complete","timestamp_quality","schema_valid","coverage_adequate","independent_source")
def score_source(source_id,checks):
 if not source_id or not isinstance(checks,dict):raise ValueError("source_id and checks required")
 unknown=set(checks)-set(FIELDS)
 if unknown:raise ValueError("unknown quality checks: "+",".join(sorted(unknown)))
 missing=[x for x in FIELDS if x not in checks]
 invalid=[x for x,v in checks.items() if not isinstance(v,bool)]
 score=sum(1 for x in FIELDS if checks.get(x) is True)
 return {"schema_version":SCHEMA,"source_id":source_id,"score":score,"max_score":len(FIELDS),"checks":checks,"missing_checks":missing,"invalid_checks":invalid,"status":"ASSESSED" if not missing and not invalid else "INCOMPLETE","limitations":["Checklist score is not a statistical reliability estimate.","Weights are uncalibrated; no automatic source truth ranking."]}
