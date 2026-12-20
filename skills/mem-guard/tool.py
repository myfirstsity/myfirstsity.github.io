#!/usr/bin/env python3
"""Проверка памяти VM: balloon, available, вердикт для тяжёлой задачи.
tool.py status [оценка_МБ] | --selftest"""
import sys,pathlib
def meminfo():
    d={}
    for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
        k,v=line.split(":"); d[k]=int(v.split()[0])//1024
    return d
def verdict(avail_mb,need_mb): return "ЛОКАЛЬНО OK" if need_mb<=min(300,avail_mb//2) else "НАРУЖУ (Actions/Kaggle/API)"
if __name__=="__main__":
    m=meminfo()
    if "--selftest" in sys.argv:
        assert m["MemTotal"]>1000 and verdict(800,100).startswith("ЛОКАЛЬНО") and verdict(800,900).startswith("НАРУЖУ")
        print(f"selftest OK total={m['MemTotal']}MB avail={m['MemAvailable']}MB balloon={m.get('Balloon',0)}MB"); raise SystemExit
    need=int(sys.argv[2]) if len(sys.argv)>2 else 300
    print(f"total={m['MemTotal']}MB balloon={m.get('Balloon',0)}MB avail={m['MemAvailable']}MB swapfree={m.get('SwapFree',0)}MB")
    print(verdict(m["MemAvailable"],need),f"оценка={need}MB")
