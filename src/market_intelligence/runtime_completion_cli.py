"""Packet integrity and completion audit CLI."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from .runtime_completion_audit import audit_runtime_packet
def main(argv=None):
 p=argparse.ArgumentParser(prog="miat-audit-packet");p.add_argument("packet");a=p.parse_args(argv)
 try:packet=json.loads(Path(a.packet).read_text(encoding="utf-8"))
 except Exception as e:p.error("cannot read packet: "+str(e))
 report=audit_runtime_packet(packet);print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False));return 2 if report["status"]=="INCOMPLETE" else 0
if __name__=="__main__":raise SystemExit(main())
