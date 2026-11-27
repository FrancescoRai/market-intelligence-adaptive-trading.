"""Local evidence retrieval command for extracted document JSON."""
import argparse,json

def main():
 p=argparse.ArgumentParser(prog="miat-knowledge-search");p.add_argument("query");p.add_argument("--root",required=True);p.add_argument("--limit",type=int,default=12);p.add_argument("--as-of");a=p.parse_args()
 from .knowledge_retrieval_local import retrieve_local_knowledge
 r=retrieve_local_knowledge(a.query,root=a.root,limit=a.limit,as_of=a.as_of);print(json.dumps(r,indent=2,ensure_ascii=False,default=str));return 0
if __name__=="__main__":raise SystemExit(main())
