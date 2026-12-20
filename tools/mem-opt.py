#!/usr/bin/env python3
"""mem-opt: честная оптимизация памяти сервера Muse.
Balloon хоста (virtio_balloon) из гостя НЕ обходится: target задаёт хост.
Что реально: статус, доп. swap на диске, сброс page cache, обёртка тяжёлых задач."""
import os, subprocess, sys, json

SWAPFILE = os.path.expanduser("~/workspace/.swapfile-igas")

def meminfo():
    d={}
    for line in open("/proc/meminfo"):
        k,v=line.split(":",1); d[k]=int(v.split()[0])//1024  # MB
    return d

def status():
    m=meminfo()
    out={"total_mb":m["MemTotal"],"balloon_mb":m.get("Balloon",0),
         "guest_real_mb":m["MemTotal"]-m.get("Balloon",0),
         "available_mb":m["MemAvailable"],"cached_mb":m["Cached"],
         "swap_total_mb":m["SwapTotal"],"swap_free_mb":m["SwapFree"],
         "zswap_mb":m.get("Zswap",0)}
    print(json.dumps(out,ensure_ascii=False,indent=1)); return out

def add_swap(gb=4):
    if os.path.exists(SWAPFILE):
        print("swapfile уже есть:",SWAPFILE); 
    else:
        subprocess.run(["fallocate","-l",f"{gb}G",SWAPFILE],check=True)
        os.chmod(SWAPFILE,0o600)
        subprocess.run(["mkswap",SWAPFILE],check=True)
    r=subprocess.run(["swapon",SWAPFILE],capture_output=True,text=True)
    print(r.stdout,r.stderr,"rc=",r.returncode)
    if r.returncode: print("swapon запрещён хостом (нет CAP_SYS_ADMIN), swapfile удаляю"); os.remove(SWAPFILE)
    status()

def _drop():
    try: open("/proc/sys/vm/drop_caches","w").write("3\n")
    except OSError as e: print("drop_caches запрещён хостом:",e)

def drop_cache():
    subprocess.run(["sync"])
    _drop()
    print("если выше нет ошибки — cache сброшен"); status()

def heavy(cmd):
    # одна тяжёлая задача за раз + низкий приоритет: защита радаров от OOM/перегруза
    os.execvp("flock",["flock","-n","/tmp/igas-heavy.lock","nice","-n","10"]+cmd)

if __name__=="__main__":
    a=sys.argv[1] if len(sys.argv)>1 else "status"
    if a=="status": status()
    elif a=="add-swap": add_swap(int(sys.argv[2]) if len(sys.argv)>2 else 4)
    elif a=="drop-cache": drop_cache()
    elif a=="heavy": heavy(sys.argv[2:])
    else: print(__doc__)
