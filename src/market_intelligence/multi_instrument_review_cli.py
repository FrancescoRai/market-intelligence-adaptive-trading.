"""CLI for a single-cutoff, multi-instrument MIATS review batch."""
import argparse,json
from pathlib import Path
from .multi_instrument_operational_review import run_multi_instrument_operational_review
def main():
 p=argparse.ArgumentParser(prog="miat-multi-review");p.add_argument("input_json");p.add_argument("--output",required=True);p.add_argument("--invoke-model",action="store_true");p.add_argument("--model");p.add_argument("--endpoint",default="http://127.0.0.1:11434/api/generate");p.add_argument("--timeout",type=int,default=120);a=p.parse_args()
 x=json.loads(Path(a.input_json).read_text(encoding="utf-8"))
 r=run_multi_instrument_operational_review(cycles=x["cycles"],as_of=x["as_of"],shared_portfolio_context=x.get("shared_portfolio_context"),multi_asset_inputs=x.get("multi_asset_inputs"),invoke_model=a.invoke_model,model=a.model,endpoint=a.endpoint,timeout_seconds=a.timeout)
 out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
 print(json.dumps({"status":r["status"],"instruments":r["counts"]["instruments"],"blocked":r["counts"]["blocked"],"cross_asset_complete":(r.get("multi_asset_intelligence") or {}).get("correlation_evidence_complete"),"output":str(out),"execution_authorized":False}))
 return 0 if r["status"]!="BLOCKED" else 2
if __name__=="__main__":raise SystemExit(main())
