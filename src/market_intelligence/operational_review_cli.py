import argparse,json
from pathlib import Path
from .operational_review_cycle import run_operational_review_cycle
def main():
 p=argparse.ArgumentParser(prog="miat-operational-review");p.add_argument("input_json");p.add_argument("--output",required=True);p.add_argument("--invoke-model",action="store_true");p.add_argument("--model");p.add_argument("--endpoint",default="http://127.0.0.1:11434/api/generate");p.add_argument("--timeout",type=int,default=120);a=p.parse_args();x=json.loads(Path(a.input_json).read_text(encoding="utf-8"))
 r=run_operational_review_cycle(perception=x["perception"],as_of=x["as_of"],artifacts=x.get("artifacts",{}),order_intent_directory=x.get("order_intent_directory"),order_intent_store_path=x.get("order_intent_store_path"),instrument=x.get("instrument"),operating_mode=x.get("operating_mode","SHADOW"),decision_context=x.get("decision_context"),historical_context=x.get("historical_context"),opportunity_context=x.get("opportunity_context"),portfolio_context=x.get("portfolio_context"),knowledge_context=x.get("knowledge_context"),operator_objectives=x.get("operator_objectives"),invoke_model=a.invoke_model,model=a.model,endpoint=a.endpoint,timeout_seconds=a.timeout)
 out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8");print(json.dumps({"status":r["status"],"output":str(out),"model_status":r["model_invocation"]["status"],"execution_authorized":False}));return 0 if r["status"]!="BLOCKED" else 2
if __name__=="__main__":raise SystemExit(main())
