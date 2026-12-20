#!/usr/bin/env python3
"""Monte Carlo бизнес-модели: клиенты/выручка, медиана и p10/p90.
tool.py sim [прогоны] [seed] | --selftest"""
import sys,random,statistics
def sim(n=1000,seed=42):
    rng=random.Random(seed); revs=[]
    for _ in range(n):
        reply=rng.uniform(.05,.20); close=rng.uniform(.10,.30); upsell=rng.uniform(.20,.50); churn=rng.uniform(.10,.30)
        clients=0; rev=0
        for day in range(180):
            if day%30==0 and day: clients*= (1-churn)
            new=10*reply*close/7  # 10 обращений/день, тест -> клиент
            clients=min(12,clients+new)
            if day%30==29: rev=clients*(990*(1-upsell)+1900*upsell)/3.3173
        revs.append(rev)
    revs.sort(); return statistics.median(revs),revs[n//10],revs[9*n//10],sum(r>=3000 for r in revs)/n
if __name__=="__main__":
    med,p10,p90,prob=sim(200 if "--selftest" in sys.argv else int(sys.argv[2]) if len(sys.argv)>2 else 1000)
    assert p10<=med<=p90
    print(f"{'selftest OK' if '--selftest' in sys.argv else 'sim'} median=${med:.0f}/мес p10=${p10:.0f} p90=${p90:.0f} P(>=$3000)={prob:.1%} (допущения, не обещание)")
