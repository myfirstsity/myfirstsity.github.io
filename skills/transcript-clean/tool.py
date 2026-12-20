#!/usr/bin/env python3
"""Чистка транскрипта и генерация SRT (тайминг по словам ~2.5 слова/сек).
tool.py srt in.txt out.srt | --selftest"""
import sys,re,pathlib
def clean(t): return re.sub(r"\s+"," ",re.sub(r"\b(ээ+|мм+|ну вот|как бы)\b","",t,flags=re.I)).strip()
def srt(t,wps=2.5):
    sents=[s.strip() for s in re.split(r"(?<=[.!?])\s+",clean(t)) if s.strip()]; out=[]; cur=0
    fmt=lambda s:f"{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},{int(s%1*1000):03d}"
    for i,s in enumerate(sents,1):
        dur=max(1.2,len(s.split())/wps); out.append(f"{i}\n{fmt(cur)} --> {fmt(cur+dur)}\n{s}\n"); cur+=dur
    return "\n".join(out)
if __name__=="__main__":
    if "--selftest" in sys.argv:
        r=srt("Привет из Ашкелона. Это тест субтитров!"); assert "-->" in r and "Ашкелона" in r
        print("selftest OK srt blocks=",r.count("-->")); raise SystemExit
    pathlib.Path(sys.argv[3]).write_text(srt(pathlib.Path(sys.argv[2]).read_text())); print("SRT готов",sys.argv[3])
