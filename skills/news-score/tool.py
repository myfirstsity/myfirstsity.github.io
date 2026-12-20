#!/usr/bin/env python3
"""Эвристический score новости по приоритетам IGAS (Украина/Израиль первыми).
tool.py score "текст" | --selftest. Эвристика, не замена глазам."""
import sys
P5="удар обстрел ракет погиб убит взрыв война баллист сирен тревог ликвидац".split()
P1="украин киев запорож харьков одесс израиль тель-авив ашкелон цахал газа хизбалл иран".split()
SHOCK="землетряс пожар наводнен катастроф хакер взлом нло коллапс обрушен".split()
WEAK="свеча праздник фестиваль конкурс выставка концерт".split()
def score(t):
    t=t.lower(); r=[]
    war=[w for w in P5 if w in t]; pri=[w for w in P1 if w in t]; sh=[w for w in SHOCK if w in t]; wk=[w for w in WEAK if w in t]
    if war and pri: s=5; r.append(f"война{war}+приоритет{pri}")
    elif war or (pri and sh): s=4; r.append(f"крупное war={war} pri={pri} shock={sh}")
    elif pri or sh: s=3; r.append(f"приоритет/шок pri={pri} shock={sh}")
    else: s=2; r.append("нет приоритета и шока")
    if wk and s<5: s=min(s,2); r.append(f"слабая тема{wk} -> мусор")
    return s,r
if __name__=="__main__":
    if "--selftest" in sys.argv:
        assert score("Ракетный удар по Запорожью, погиб человек")[0]==5
        assert score("Свеча в окне вместо праздника")[0]==2
        assert score("Землетрясение, обрушение здания")[0]>=3
        print("selftest OK 5/2/3"); raise SystemExit
    s,r=score(sys.argv[2]); print(s,"; ".join(r))
