"""Explicitly invoke a local model against a previously saved perception bundle."""
import argparse,json

def main():
    p=argparse.ArgumentParser(prog="miat-local-analyze")
    p.add_argument("perception_json"); p.add_argument("--model",required=True)
    p.add_argument("--endpoint",default="http://127.0.0.1:11434/api/generate")
    p.add_argument("--timeout",type=int,default=120); p.add_argument("--output",required=True)
    a=p.parse_args()
    from pathlib import Path
    from .local_model_adapter import invoke_local_model
    perception=json.loads(Path(a.perception_json).read_text(encoding="utf-8"))
    result=invoke_local_model(perception,model=a.model,endpoint=a.endpoint,timeout_seconds=a.timeout)
    target=Path(a.output); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":result.get("status"),"output":str(target),"execution_authorized":False},indent=2))
    return 0 if result.get("status")=="RESPONSE_RECEIVED" else 2
if __name__=="__main__":
    raise SystemExit(main())
