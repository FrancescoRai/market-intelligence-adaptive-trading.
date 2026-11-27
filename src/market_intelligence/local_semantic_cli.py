"""CLI for building and querying local semantic evidence indexes."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser(prog="miat-semantic-knowledge");sub=p.add_subparsers(dest="mode",required=True)
 b=sub.add_parser("build");b.add_argument("records_json");b.add_argument("--model",required=True);b.add_argument("--endpoint",default="http://127.0.0.1:11434/api/embed");b.add_argument("--output",required=True)
 q=sub.add_parser("search");q.add_argument("query");q.add_argument("--model",required=True);q.add_argument("--endpoint",default="http://127.0.0.1:11434/api/embed");q.add_argument("--index",required=True);q.add_argument("--limit",type=int,default=8)
 a=p.parse_args()
 from .local_semantic_retrieval import build_embedding_index,retrieve_semantic
 if a.mode=="build":
  payload=json.loads(Path(a.records_json).read_text(encoding="utf-8"));records=payload.get("records",payload) if isinstance(payload,dict) else payload
  r=build_embedding_index(records,model=a.model,endpoint=a.endpoint,index_path=a.output)
 else:r=retrieve_semantic(a.query,index_path=a.index,model=a.model,endpoint=a.endpoint,limit=a.limit)
 print(json.dumps(r,indent=2,ensure_ascii=False,default=str));return 0 if r.get("status") in ("INDEXED","FOUND","EMPTY") else 2
if __name__=="__main__":raise SystemExit(main())
