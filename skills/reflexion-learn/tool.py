#!/usr/bin/env python3
"""Эпизодическая память Reflexion: learn/recall уроков в JSONL.
tool.py learn "урок" | recall "тема" | --selftest"""
import sys,json,pathlib,time,re
DB=pathlib.Path.home()/"workspace/self-improve/lessons.jsonl"
def learn(text,db=DB):
    db.parent.mkdir(parents=True,exist_ok=True)
    with db.open("a") as f: f.write(json.dumps({"ts":time.time(),"lesson":text},ensure_ascii=False)+"\n")
def recall(q,db=DB):
    if not db.exists(): return []
    words=set(re.findall(r"[a-zа-яё]{4,}",q.lower())); out=[]
    for line in db.read_text().splitlines():
        d=json.loads(line); score=len(words & set(re.findall(r"[a-zа-яё]{4,}",d["lesson"].lower())))
        if score: out.append((score,d["lesson"]))
    return [l for _,l in sorted(out,reverse=True)[:5]]
if __name__=="__main__":
    if "--selftest" in sys.argv:
        import tempfile; p=pathlib.Path(tempfile.mktemp())
        learn("дубли проверять до публикации новости",p); learn("погода картинкой в 23:00",p)
        assert recall("дубли публикации",p)[0].startswith("дубли"); print("selftest OK learn/recall"); raise SystemExit
    if sys.argv[1]=="learn": learn(sys.argv[2]); print("записано")
    else: print("\n".join(recall(sys.argv[2])) or "уроков по теме нет")
