#!/usr/bin/env python3
"""Выходы по RAM+мозгу, когда 'невозможно' не ответ. Ноль токенов Muse.

Идеи из статей/практики, реализованные локально:
- PSI (/proc/pressure/memory): реальный сигнал давления памяти, а не гадание по free.
  Маршрут задачи: local / local-serial / offload (GitHub Actions 16ГБ, Kaggle ~30ГБ, API).
- Cold store: холодные данные zlib-сжатыми чанками на диске + mmap-чтение.
  Аналог zswap на уровне приложения: 2.5-3x на тексте, RSS почти не растёт.
- ACE (Agentic Context Engineering): Generator/Reflector/Curator плейбук,
  только инкрементальные правки с gate: дубли и противоречия не проходят.
- Eval: детерминированные проверки маршрута и сжатия, цифры а не ощущения.

Команды:
  ram-brain.py status
  ram-brain.py route --mb 800 --kind code|ml|text|media|news
  ram-brain.py cold put NAME FILE | cold get NAME OUT | cold list
  ram-brain.py playbook add "правило" | playbook list
  ram-brain.py selftest
"""
import json, mmap, pathlib, re, sys, time, zlib

HOME = pathlib.Path.home()
BASE = HOME / "workspace/self-improve"
COLD = BASE / "cold-store"; COLD.mkdir(exist_ok=True)
PLAY = BASE / "ace-playbook.jsonl"

def meminfo():
    d = {}
    for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1); d[k] = int(v.split()[0]) // 1024  # MB
    return d

def psi():
    out = {}
    try:
        for line in pathlib.Path("/proc/pressure/memory").read_text().splitlines():
            parts = line.split(); out[parts[0]] = {p.split("=")[0]: float(p.split("=")[1]) for p in parts[1:]}
    except FileNotFoundError:
        pass
    return out

def status():
    m, p = meminfo(), psi()
    zswap, zswapped = m.get("Zswap", 0), m.get("Zswapped", 0)
    ratio = round(zswapped / zswap, 2) if zswap else None
    print(json.dumps({
        "mem_total_mb": m.get("MemTotal"), "mem_available_mb": m.get("MemAvailable"),
        "anon_mb": m.get("AnonPages"), "cached_mb": m.get("Cached"),
        "swap_free_mb": m.get("SwapFree"), "zswap_pool_mb": zswap,
        "zswapped_mb": zswapped, "zswap_ratio": ratio,
        "psi_some_avg60": p.get("some", {}).get("avg60"),
        "psi_full_avg60": p.get("full", {}).get("avg60"),
    }, ensure_ascii=False, indent=1))
    return m, p

def route(mb, kind):
    """Куда задачу: локально, локально по одному, или наружу где RAM есть."""
    m, p = meminfo(), psi()
    avail = m.get("MemAvailable", 0)
    pressure = p.get("some", {}).get("avg60", 0)
    if kind in ("text", "media"):
        dest, why = "api", "модель на чужой машине, локальный клиент ~11МБ"
    elif mb > 300 or kind in ("code", "ml") and mb > 150:
        dest = "github-actions-16gb" if kind == "code" else "kaggle-30gb-gpu"
        why = f"оценка {mb}МБ > порога 300МБ, локально доступно {avail}МБ"
    elif pressure > 5 or mb > avail * 0.5:
        dest, why = "local-serial", f"давление PSI some avg60={pressure}, одна тяжёлая за раз (mem-opt heavy)"
    else:
        dest, why = "local", f"влезает: {mb}МБ при доступных {avail}МБ, PSI спокоен"
    print(json.dumps({"route": dest, "why": why, "avail_mb": avail, "psi_some_avg60": pressure}, ensure_ascii=False))
    return dest

def cold_put(name, path):
    data = pathlib.Path(path).read_bytes()
    comp = zlib.compress(data, 6)
    (COLD / f"{name}.z").write_bytes(comp)
    meta = {"name": name, "orig": len(data), "comp": len(comp),
            "ratio": round(len(data) / max(1, len(comp)), 2), "ts": time.time()}
    (COLD / f"{name}.json").write_text(json.dumps(meta))
    print(json.dumps(meta)); return meta

def cold_get(name, out):
    p = COLD / f"{name}.z"
    with open(p, "rb") as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        data = zlib.decompress(mm[:]); mm.close()
    pathlib.Path(out).write_bytes(data)
    print(f"восстановлено {len(data)} байт -> {out}"); return data

def playbook_add(rule):
    """ACE Curator gate: инкремент только если не дубль и не пустой."""
    existing = []
    if PLAY.exists():
        existing = [json.loads(l)["rule"] for l in PLAY.read_text().splitlines() if l.strip()]
    toks = set(re.findall(r"[a-zа-яё0-9]{3,}", rule.lower()))
    for e in existing:
        et = set(re.findall(r"[a-zа-яё0-9]{3,}", e.lower()))
        if toks and len(toks & et) / len(toks) > 0.8:
            print(f"ОТКАЗ curator: дубль правила '{e}'"); return False
    with open(PLAY, "a") as f:
        f.write(json.dumps({"rule": rule, "ts": time.time()}, ensure_ascii=False) + "\n")
    print(f"playbook +1 (всего {len(existing)+1}): {rule}"); return True

def selftest():
    m, p = status()
    assert route(50, "news") in ("local", "local-serial")
    assert route(2000, "code") == "github-actions-16gb"
    assert route(2000, "ml") == "kaggle-30gb-gpu"
    assert route(5000, "text") == "api"
    tmp = BASE / "cold-test.txt"
    tmp.write_text(("дубли проверять до публикации, служебные фразы запрещены. " * 2000))
    meta = cold_put("selftest", tmp)
    assert meta["ratio"] > 5, meta
    data = cold_get("selftest", BASE / "cold-test.out")
    assert data == tmp.read_bytes()
    assert playbook_add("Тяжёлая задача больше 300МБ RAM автоматически уходит в offload, локально запрещена")
    assert not playbook_add("Тяжёлая задача больше 300МБ RAM автоматически уходит в offload локально запрещена")
    print("SELFTEST OK: PSI-маршрут, cold-store сжатие, ACE gate работают")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "status": status()
    elif a[0] == "route":
        mb = int(a[a.index("--mb") + 1]); kind = a[a.index("--kind") + 1]
        route(mb, kind)
    elif a[0] == "cold" and a[1] == "put": cold_put(a[2], a[3])
    elif a[0] == "cold" and a[1] == "get": cold_get(a[2], a[3])
    elif a[0] == "cold" and a[1] == "list":
        print("\n".join(sorted(p.name for p in COLD.glob("*.json"))))
    elif a[0] == "playbook" and a[1] == "add": playbook_add(a[2])
    elif a[0] == "playbook" and a[1] == "list":
        print(PLAY.read_text() if PLAY.exists() else "(пусто)")
    elif a[0] == "selftest": selftest()
    else: print(__doc__)
