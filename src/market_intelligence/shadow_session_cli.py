"""CLI for append-only shadow session lifecycle records."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .shadow_session_engine import append_event, build_session_review

def main(argv=None)->int:
 p=argparse.ArgumentParser(description="Offline shadow-session event ledger (no trading)")
 sub=p.add_subparsers(dest="command",required=True)
 ev=sub.add_parser("event");ev.add_argument("--root",default="data/shadow_sessions");ev.add_argument("--instrument",required=True);ev.add_argument("--session-id",required=True);ev.add_argument("--event-id",required=True);ev.add_argument("--type",required=True,choices=["START","PAUSE","RESUME","CHECKPOINT","CLOSE","ABORT"]);ev.add_argument("--occurred-at",required=True);ev.add_argument("--recorded-at",required=True);ev.add_argument("--payload-json",default="{}")
 rv=sub.add_parser("review");rv.add_argument("--root",default="data/shadow_sessions");rv.add_argument("--instrument",required=True);rv.add_argument("--session-id",required=True)
 args=p.parse_args(argv)
 if args.command=="event":
  payload=json.loads(args.payload_json)
  path=append_event(Path(args.root),{"event_id":args.event_id,"session_id":args.session_id,"instrument":args.instrument,"event_type":args.type,"occurred_at":args.occurred_at,"recorded_at":args.recorded_at,"payload":payload})
  print(json.dumps({"status":"EVENT_RECORDED","path":str(path),"execution_authorized":False},indent=2))
 else:
  print(json.dumps(build_session_review(args.root,instrument=args.instrument,session_id=args.session_id),indent=2,ensure_ascii=False))
 return 0
if __name__=="__main__":raise SystemExit(main())
