#!/usr/bin/env python3
"""Куда вынести задачу: виртуальная RAM IGAS.
tool.py route "задача" [МБ] | --selftest"""
import sys
def route(t,mb=0):
    t=t.lower()
    if any(w in t for w in "модел обуч рендер видео-монтаж whisper расшифр".split()) or mb>8000: return "Kaggle (~30GB RAM+GPU)"
    if any(w in t for w in "сборк тест код деплой ci".split()) or mb>300: return "GitHub Actions (16GB RAM)"
    if any(w in t for w in "картинк генерац".split()): return "Agnes/Cloudflare Workers AI"
    if any(w in t for w in "сайт лендинг борд".split()): return "Cloudflare Pages"
    return "локально / быстрый API"
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert "Kaggle" in route("обучение модели"); assert "Actions" in route("сборка проекта",500)
        assert "Pages" in route("лендинг сайт"); print("selftest OK kaggle/actions/pages"); raise SystemExit
    print(route(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 0))
