#!/usr/bin/env python3
"""Проверка дубля новости ДО публикации. Ноль токенов/API.
Использование: tool.py check "заголовок текст" [журнал.md] | tool.py --selftest"""
import re,sys,pathlib
STOP=set("в на и с по за из от до что это как для при не а но у о к же бы".split())
def toks(t): return {w for w in re.findall(r"[a-zа-яё0-9]{3,}",t.lower()) if w not in STOP}
def jac(a,b): return len(a&b)/max(1,len(a|b))
def check(text,journal):
    t=toks(text); best=(0,"")
    for line in pathlib.Path(journal).read_text(errors="ignore").splitlines():
        if len(line)<25: continue
        s=jac(t,toks(line))
        if s>best[0]: best=(s,line.strip()[:160])
    return best
if __name__=="__main__":
    if "--selftest" in sys.argv:
        import tempfile,os
        p=tempfile.mktemp(); pathlib.Path(p).write_text("Крым полностью обесточен после удара по подстанции message 13081\nПогода в Киеве завтра\n")
        s,l=check("Крым обесточен полностью, удар по подстанции",p); assert s>=0.40,(s,l)
        s2,_=check("Землетрясение в Японии магнитуда семь",p); assert s2<0.40,s2
        print(f"selftest OK dup={s:.2f} new={s2:.2f}"); raise SystemExit
    j=sys.argv[3] if len(sys.argv)>3 else str(pathlib.Path.home()/"workspace/goals/goal/hidden_files/telegram-posts.md")
    s,l=check(sys.argv[2],j); print(f"{'ДУБЛЬ' if s>=0.40 else 'НОВАЯ'} similarity={s:.2f}\n{l}")
