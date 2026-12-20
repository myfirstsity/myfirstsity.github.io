#!/usr/bin/env python3
"""news-extract: clean article text (trafilatura) or video metadata (yt-dlp) as JSON. Free, no keys.
Usage: news-extract.py article|video URL"""
import json, subprocess, sys
def article(url):
    import trafilatura
    html = subprocess.run(["curl","-sL","-m","20","-A","Mozilla/5.0",url],capture_output=True,text=True).stdout
    if not html: return {"error":"fetch failed","url":url}
    data = trafilatura.extract(html, output_format="json", with_metadata=True)
    return json.loads(data) if data else {"error":"no text","url":url}
def video(url):
    r = subprocess.run([sys.executable,"-m","yt_dlp","--no-check-certificates","-j","--no-playlist",url],capture_output=True,text=True,timeout=90)
    if r.returncode: return {"error":r.stderr[-300:],"url":url}
    d=json.loads(r.stdout)
    return {k:d.get(k) for k in ("title","uploader","upload_date","duration","webpage_url","thumbnail")}
if __name__=="__main__":
    print(json.dumps(article(sys.argv[2]) if sys.argv[1]=="article" else video(sys.argv[2]),ensure_ascii=False)[:1500])
