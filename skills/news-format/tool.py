#!/usr/bin/env python3
"""Валидатор формата новости IGAS + similarity с источником.
tool.py check caption.txt [source.txt] | --selftest"""
import re,sys,pathlib,difflib
BAD=["вертикальный ролик","без музыки","оригинальный звук","как ии","скрипт"]
def validate(cap,src=""):
    errs=[]; lines=[l for l in cap.strip().splitlines() if l.strip()]
    body=" ".join(lines[1:-1]) if len(lines)>2 else cap
    words=len(re.findall(r"\S+",body))
    if not 35<=words<=55: errs.append(f"слов в теле {words}, надо 35-55")
    if "http" in cap or "t.me" in cap: errs.append("ссылка в Telegram запрещена")
    if "#" in cap: errs.append("хэштег в Telegram запрещён")
    if not re.search(r"Источник:",cap): errs.append("нет Источник:")
    for b in BAD:
        if b in cap.lower(): errs.append(f"служебная фраза: {b}")
    sim=0
    if src:
        norm=lambda t:" ".join(re.findall(r"[a-zа-яё0-9]+",t.lower()))
        sim=difflib.SequenceMatcher(None,norm(cap),norm(src)).ratio()
        if sim>=0.55: errs.append(f"копипаста similarity={sim:.2f} >=0.55")
    return errs,words,sim
if __name__=="__main__":
    if "--selftest" in sys.argv:
        body=" ".join(["слово"]*40); cap=f"🔥 Заголовок\n\n{body}\nИсточник: Reuters"
        e,w,s=validate(cap,"совсем другой текст про погоду"); assert not e and w==40,(e,w)
        e2,_,_=validate(cap+" https://x #тег"); assert len(e2)>=2,e2
        print("selftest OK words=40 bad-caught=",len(e2)); raise SystemExit
    cap=pathlib.Path(sys.argv[2]).read_text(); src=pathlib.Path(sys.argv[3]).read_text() if len(sys.argv)>3 else ""
    e,w,s=validate(cap,src); print(f"words={w} similarity={s:.2f}"); print("\n".join(e) if e else "ФОРМАТ OK"); sys.exit(1 if e else 0)
