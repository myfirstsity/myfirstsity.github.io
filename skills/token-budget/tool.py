#!/usr/bin/env python3
"""Оценка токенов текста (RU ~2.2 симв/токен, EN ~4) и рекомендация lane.
tool.py estimate file.txt | --selftest"""
import sys,pathlib,re
def estimate(t):
    ru=len(re.findall(r"[а-яёА-ЯЁ]",t)); other=len(t)-ru
    return int(ru/2.2+other/4)
def lane(tokens,heavy=False):
    if heavy or tokens>20000: return "deep: Gemini/GLM/Kilo + критик, Muse только решение"
    if tokens>3000: return "smart: Groq+Agnes, Muse собирает"
    return "fast: Groq/Agnes или скрипт, Muse 0-1k токенов"
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert estimate("привет мир "*100)>400; assert "fast" in lane(100); assert "deep" in lane(50000)
        print("selftest OK estimate/lane"); raise SystemExit
    t=pathlib.Path(sys.argv[2]).read_text(errors="ignore"); n=estimate(t); print(f"~{n} токенов; {lane(n)}")
