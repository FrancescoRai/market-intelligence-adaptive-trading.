"""CLI for the local, read-only runtime shadow-cycle."""
from __future__ import annotations
import argparse,json
def main():
 parser=argparse.ArgumentParser(prog="miat-runtime-shadow");parser.add_argument("--symbol",required=True);parser.add_argument("--timeframes",default="M15,H1,H4,D1");parser.add_argument("--as-of");parser.add_argument("--market-data-root")
 args=parser.parse_args()
 from .runtime_shadow_cycle import run_runtime_shadow_cycle
 result=run_runtime_shadow_cycle(symbol=args.symbol,timeframes=tuple(x.strip().upper() for x in args.timeframes.split(",") if x.strip()),as_of=args.as_of,market_data_root=args.market_data_root)
 print(json.dumps({"packet_hash":result["packet_hash"],"status":result["status"],"quality_veto":result["quality_veto"],"execution_authorized":False},indent=2));return 0
if __name__=="__main__":raise SystemExit(main())
