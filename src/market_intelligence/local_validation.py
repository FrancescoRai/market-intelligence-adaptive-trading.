"""Local-only verification runner. Never uploads results or invokes GitHub CI.
Run: python -m market_intelligence.local_validation [--skip-tests] [--skip-ruff]
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

def run(argv=None):
 parser=argparse.ArgumentParser(description="MIATS local validation; no network, no GitHub Actions.")
 parser.add_argument("--skip-tests",action="store_true")
 parser.add_argument("--skip-ruff",action="store_true")
 parser.add_argument("--output",default="data/validation/local-validation-report.json")
 args=parser.parse_args(argv)
 root=Path(__file__).resolve().parents[2]
 results=[]
 def cmd(label,argv):
  try:
   p=subprocess.run(argv,cwd=root,text=True,capture_output=True,timeout=1800)
   results.append({"name":label,"status":"PASS" if p.returncode==0 else "FAIL","returncode":p.returncode,"stdout":p.stdout[-12000:],"stderr":p.stderr[-12000:]})
  except Exception as e:results.append({"name":label,"status":"ERROR","error":type(e).__name__+": "+str(e)})
 cmd("compileall",[sys.executable,"-m","compileall","-q","src"])
 cmd("package_import",[sys.executable,"-c","import market_intelligence; import market_intelligence.cli"])
 cmd("cli_help",[sys.executable,"-m","market_intelligence","--help"])
 if not args.skip_tests:cmd("pytest",[sys.executable,"-m","pytest","-q"])
 if not args.skip_ruff:cmd("ruff_check",[sys.executable,"-m","ruff","check","src","tests"])
 payload={"schema_version":"miats-local-validation/0.1.0","generated_at":datetime.now(timezone.utc).isoformat(),"scope":"LOCAL ONLY; no network actions; no broker connection; no order execution","results":results,"status":"PASS" if all(x["status"]=="PASS" for x in results) else "FAIL"}
 out=root/args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(json.dumps(payload,indent=2,ensure_ascii=False))
 return 0 if payload["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(run())
