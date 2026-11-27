"""Single local review-only runner for the integrated shadow cycle."""
from __future__ import annotations
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
from .runtime_shadow_cycle import run_runtime_shadow_cycle
from .settings import settings\nfrom .mt5_adapter import _safe_symbol
def main(argv=None):
 p=argparse.ArgumentParser(prog="miat-shadow-run")
 p.add_argument("--symbol",required=True);p.add_argument("--timeframes",default="M15,H1,H4,D1")
 p.add_argument("--as-of",default=None);p.add_argument("--market-data-root",default=None)
 p.add_argument("--output",default=None)
 a=p.parse_args(argv)
 tfs=tuple(x.strip() for x in a.timeframes.split(",") if x.strip())
 if not tfs:p.error("at least one timeframe is required")
 cutoff=a.as_of or datetime.now(timezone.utc).isoformat()
 packet=run_runtime_shadow_cycle(symbol=a.symbol,timeframes=tfs,as_of=cutoff,market_data_root=a.market_data_root)
 out=Path(a.output) if a.output else settings.data_dir/"runtime_shadow_cycle"/_safe_symbol(a.symbol)/"latest-review.json"
 out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps(packet,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\\n",encoding="utf-8")
 print(json.dumps({"status":packet.get("status"),"instrument":packet.get("instrument"),"as_of":packet.get("as_of"),"packet_hash":packet.get("packet_hash"),"packet_path":str(out),"execution_authorized":False},indent=2))
 return 0 if packet.get("status") not in {"BLOCKED"} else 2
if __name__=="__main__":raise SystemExit(main())
