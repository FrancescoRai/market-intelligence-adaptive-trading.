"""CLI for integrated shadow-cycle and offline review utilities."""
import argparse,json
from pathlib import Path
from .integrated_shadow_cycle import run_cycle,persist_cycle
from .decision_risk_bridge import build_decision_risk_bridge
from .decision_risk_archive import persist_bridge
from .shadow_session_aggregate import aggregate_shadow_sessions

def main(argv=None):
 p=argparse.ArgumentParser(description="Review-only shadow cycle utilities")
 sub=p.add_subparsers(dest="command")
 old=p.add_argument_group("legacy integrated-cycle options")
 p.add_argument("--bundle");p.add_argument("--root",default="data/integrated_shadow_cycles");p.add_argument("--persist",action="store_true")
 b=sub.add_parser("bridge");b.add_argument("--decision",required=True);b.add_argument("--risk",required=True);b.add_argument("--as-of",required=True);b.add_argument("--archive-root",default=None)
 a=sub.add_parser("aggregate-sessions");a.add_argument("--root",default="data/shadow_sessions");a.add_argument("--instrument",required=True)
 args=p.parse_args(argv)
 if args.command=="bridge":
  d=json.loads(Path(args.decision).read_text(encoding="utf-8"));r=json.loads(Path(args.risk).read_text(encoding="utf-8"));out=build_decision_risk_bridge(decision=d,risk_review=r,as_of=args.as_of);archive=persist_bridge(args.archive_root,out) if args.archive_root else None;print(json.dumps({"bridge":out,"archive":archive},indent=2,ensure_ascii=False,allow_nan=False));return 0
 if args.command=="aggregate-sessions":print(json.dumps(aggregate_shadow_sessions(args.root,instrument=args.instrument),indent=2,ensure_ascii=False,allow_nan=False));return 0
 if not args.bundle:p.error("legacy mode requires --bundle or choose a subcommand")
 packet=run_cycle(json.loads(Path(args.bundle).read_text(encoding="utf-8")));path=persist_cycle(packet,args.root) if args.persist else None
 print(json.dumps({"packet":packet,"persisted_path":str(path) if path else None},indent=2,ensure_ascii=False));return 0
if __name__=="__main__":raise SystemExit(main())
