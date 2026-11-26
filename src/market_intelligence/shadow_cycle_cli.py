"""CLI for integrated review-only shadow cycle."""
import argparse,json
from pathlib import Path
from .integrated_shadow_cycle import run_cycle,persist_cycle
def main(argv=None):
 p=argparse.ArgumentParser();p.add_argument("--bundle",required=True);p.add_argument("--root",default="data/integrated_shadow_cycles");p.add_argument("--persist",action="store_true");a=p.parse_args(argv)
 packet=run_cycle(json.loads(Path(a.bundle).read_text(encoding="utf-8")));path=persist_cycle(packet,a.root) if a.persist else None
 print(json.dumps({"packet":packet,"persisted_path":str(path) if path else None},indent=2,ensure_ascii=False));return 0
if __name__=="__main__":raise SystemExit(main())
