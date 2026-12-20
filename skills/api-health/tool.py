#!/usr/bin/env python3
"""Параллельный пинг публичных endpoint бесплатных API (без ключей в коде).
tool.py ping | --selftest (офлайн проверка конфига)"""
import sys,urllib.request,concurrent.futures,time
URLS={"Kilo":"https://ai-gateway.kilo.ai/api/v1/models","OpenRouter":"https://openrouter.ai/api/v1/models",
"GrexLabs":"https://www.grexlabs.in/api/v1/models","Cloudflare":"https://www.cloudflare.com",
"TzevaAdom":"https://api.tzevaadom.co.il/notifications"}
def ping(item):
    name,url=item; t=time.time()
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"igas-health"})
        with urllib.request.urlopen(req,timeout=8) as r: return name,r.status,round(time.time()-t,2)
    except Exception as e: return name,getattr(e,"code",type(e).__name__),round(time.time()-t,2)
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert len(URLS)>=5 and all(u.startswith("https://") for u in URLS.values())
        print(f"selftest OK endpoints={len(URLS)}"); raise SystemExit
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for n,s,dt in ex.map(ping,URLS.items()): print(n,s,f"{dt}s")
