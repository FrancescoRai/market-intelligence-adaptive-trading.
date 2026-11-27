"""Build a local knowledge index from registry JSON created by pdf_registry."""
import argparse,json

def main():
 p=argparse.ArgumentParser(prog="miat-index-pdfs");p.add_argument("--registry-root",required=True);p.add_argument("--output",required=True);p.add_argument("--chunk-chars",type=int,default=1800);p.add_argument("--overlap",type=int,default=180);a=p.parse_args()
 from .local_pdf_knowledge_index import build_local_pdf_knowledge_index
 r=build_local_pdf_knowledge_index(registry_root=a.registry_root,index_path=a.output,chunk_chars=a.chunk_chars,overlap=a.overlap);print(json.dumps(r,indent=2));return 0 if r.get("status")=="INDEXED" else 2
if __name__=="__main__":raise SystemExit(main())
