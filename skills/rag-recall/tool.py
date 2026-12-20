#!/usr/bin/env python3
"""Обёртка RAG-пула brain.py: query/lessons/stats, ноль токенов.
tool.py query "текст" | lessons | --selftest"""
import sys,subprocess,pathlib
BRAIN=str(pathlib.Path.home()/"workspace/self-improve/brain.py")
def run(args): return subprocess.run([sys.executable,BRAIN]+args,capture_output=True,text=True,timeout=60)
if __name__=="__main__":
    if "--selftest" in sys.argv:
        r=run(["stats"]); assert r.returncode==0,r.stderr; print("selftest OK",r.stdout.strip()[:120]); raise SystemExit
    r=run(sys.argv[1:]); print(r.stdout or r.stderr); sys.exit(r.returncode)
