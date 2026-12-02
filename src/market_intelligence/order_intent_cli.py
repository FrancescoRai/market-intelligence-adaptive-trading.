"""Administrative CLI for the append-only offline order-intent journal."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from .order_intent_store import OrderIntentEventStore

def main(argv=None):
 p=argparse.ArgumentParser(prog="miat-order-intents");sub=p.add_subparsers(dest="command",required=True)
 init=sub.add_parser("init");init.add_argument("--db",required=True);init.add_argument("--input-json",required=True);init.add_argument("--reason",default="INITIAL_DRAFT")
 trans=sub.add_parser("transition");trans.add_argument("--db",required=True);trans.add_argument("--intent-id",required=True);trans.add_argument("--to-status",required=True);trans.add_argument("--at",required=True);trans.add_argument("--reason",required=True);trans.add_argument("--expected-version",type=int,required=True);trans.add_argument("--reference-json")
 show=sub.add_parser("show");show.add_argument("--db",required=True);show.add_argument("--intent-id",required=True)
 verify=sub.add_parser("verify");verify.add_argument("--db",required=True);verify.add_argument("--intent-id",required=True)
 reconcile=sub.add_parser("reconcile");reconcile.add_argument("--db",required=True);reconcile.add_argument("--as-of",required=True);reconcile.add_argument("--instrument");reconcile.add_argument("--output")
 book=sub.add_parser("book");book.add_argument("--db",required=True);book.add_argument("--as-of",required=True);book.add_argument("--instrument");book.add_argument("--output")
 a=p.parse_args(argv);store=OrderIntentEventStore(a.db)
 if a.command=="init":
  result=store.initialize(json.loads(Path(a.input_json).read_text(encoding="utf-8")),reason=a.reason)
 elif a.command=="transition":
  reference=json.loads(Path(a.reference_json).read_text(encoding="utf-8")) if a.reference_json else None
  result=store.transition(a.intent_id,to_status=a.to_status,at=a.at,reason=a.reason,expected_version=a.expected_version,reference=reference)
 elif a.command=="show":result=store.get(a.intent_id)
 elif a.command=="verify":result=store.verify(a.intent_id)
 elif a.command=="reconcile":result=store.reconcile(as_of=a.as_of,instrument=a.instrument)
 else:result=store.review_book(as_of=a.as_of,instrument=a.instrument)
 output=getattr(a,"output",None)
 encoded=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
 if output:
  target=Path(output);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(encoded,encoding="utf-8")
 else:print(encoded,end="")
 return 0 if not isinstance(result,dict) or result.get("status") not in {"INVALID","BLOCKED"} else 2
if __name__=="__main__":raise SystemExit(main())
