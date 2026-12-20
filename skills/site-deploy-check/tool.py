#!/usr/bin/env python3
"""Проверка живого URL: статус, время, размер, title.
tool.py check https://... | --selftest (офлайн парсинг title)"""
import sys,urllib.request,time,re
def title_of(html):
    m=re.search(r"<title>(.*?)</title>",html,re.I|re.S); return m.group(1).strip() if m else ""
def check(url):
    t=time.time(); req=urllib.request.Request(url,headers={"User-Agent":"igas-check"})
    with urllib.request.urlopen(req,timeout=15) as r:
        body=r.read(2_000_000).decode(errors="ignore"); return r.status,round(time.time()-t,2),len(body),title_of(body)
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert title_of("<title>IGAS Board</title>")=="IGAS Board"; print("selftest OK title-parse"); raise SystemExit
    print(check(sys.argv[2]))
