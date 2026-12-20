#!/usr/bin/env python3
"""Маршрут задачи на бесплатные API IGAS по скорости/уму.
tool.py route "задача" | --selftest"""
import sys
CHAINS={"fast":["Groq GPT-OSS 120B (1.8s,96/100)","Agnes (1.2s)","Gemini"],
"smart":["Groq+Agnes параллельно","критик Gemini","Kilo fallback"],
"deep":["Gemini","GLM 5.3 OpenRouter :free","Kilo","Z.AI","критик другой семьи"],
"media":["Agnes image/video","Cloudflare Workers AI","Pollinations запасной"],
"audio":["Vaaya transcribe","Groq Whisper","Fish Audio TTS"]}
def route(t):
    t=t.lower()
    if any(w in t for w in "новост перепис заголовок срочно".split()): return "fast"
    if any(w in t for w in "картинк видео изображ".split()): return "media"
    if any(w in t for w in "расшифр аудио голос озвуч".split()): return "audio"
    if any(w in t for w in "код архитектур бизнес аналитик план симуляц фактчек".split()): return "deep"
    return "smart"
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert route("переписать новость срочно")=="fast"; assert route("написать код и план")=="deep"
        assert route("сгенерировать видео")=="media"; print("selftest OK fast/deep/media"); raise SystemExit
    lane=route(sys.argv[2]); print(lane," -> ".join(CHAINS[lane]))
