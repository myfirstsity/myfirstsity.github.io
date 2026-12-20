#!/usr/bin/env python3
"""SEO-аудит HTML файла/строки: баллы и пропуски.
tool.py check page.html | --selftest"""
import sys,re,pathlib
CHECKS=[("title",r"<title>.{10,70}</title>"),("meta description",r'name="description" content=".{50,170}"'),
("h1 один",None),("canonical",r'rel="canonical"'),("og:title",r'property="og:title"'),
("og:image",r'property="og:image"'),("lang",r'<html[^>]+lang='),("schema json-ld",r'application/ld\+json'),
("viewport",r'name="viewport"')]
def audit(html):
    out=[]
    for name,pat in CHECKS:
        ok=(len(re.findall(r"<h1[ >]",html))==1) if pat is None else bool(re.search(pat,html,re.I|re.S))
        out.append((name,ok))
    imgs=re.findall(r"<img[^>]*>",html); noalt=[i for i in imgs if "alt=" not in i]
    out.append((f"img alt ({len(imgs)-len(noalt)}/{len(imgs)})",not noalt))
    return out
if __name__=="__main__":
    if "--selftest" in sys.argv:
        good='<html lang="ru"><head><title>Видеограф Ашкелон — IGAS</title><meta name="description" content="'+'x'*80+'"><meta name="viewport" content="w"><link rel="canonical" href="https://x"><meta property="og:title" content="t"><meta property="og:image" content="i"><script type="application/ld+json">{}</script></head><body><h1>Hi</h1><img src="a.jpg" alt="камера"></body></html>'
        a=audit(good); assert all(ok for _,ok in a),a; assert not all(ok for _,ok in audit("<html><body>hi"))
        print(f"selftest OK {sum(ok for _,ok in a)}/{len(a)}"); raise SystemExit
    a=audit(pathlib.Path(sys.argv[2]).read_text(errors="ignore"))
    for n,ok in a: print(("OK " if ok else "НЕТ"),n)
    print(f"score {sum(ok for _,ok in a)}/{len(a)}")
