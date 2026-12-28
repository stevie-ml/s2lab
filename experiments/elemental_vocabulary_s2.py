"""Classical elements (fire/water/earth/air) vocabulary vs entropy-matched baseline S2."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
E={"fire":"fire fires flame flames burn burning burned burns blaze ember embers ash ashes smoke spark sparks flaming fiery".split(),
"water":"water waters sea seas ocean river rivers rain wave waves tide stream streams flood drown drowned dew tears lake spring".split(),
"earth":"earth ground soil dust stone stones rock rocks clay mud field fields hill hills mountain mountains grave sand".split(),
"air":"air wind winds breath breathe sky skies cloud clouds breeze storm mist fog bird birds wing wings".split()}
lk={w:k for k,v in E.items() for w in v}
data=json.load(open("results/corpus_results.json"))
rows=[]
for p in data:
    T=p["tokens"]
    for t in T:
        if t.get("p_newline",0)>=0.9 or not t["token"].strip(): continue
        w=t["token"].strip().lower()
        k=lk.get(w) if t["token"].startswith(" ") or True else None
        rows.append((t["entropy"],t["s2"],k or "other",w,p["metadata"]["era"]))
bins=defaultdict(list)
for h,s,*_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={"N":len(rows),"base":st.mean(r[1] for r in rows)}
print(out)
for k in list(E)+["all"]:
    rs=[r for r in rows if (r[2]!="other" if k=="all" else r[2]==k)]
    d=[s-bm[int(h)] for h,s,*_ in rs]; lo,hi=ci(d)
    out[k]=dict(n=len(rs),s2=st.mean(r[1] for r in rs),H=st.mean(r[0] for r in rs),matched=st.mean(d),lo=lo,hi=hi)
    print(k,{a:round(b,2) for a,b in out[k].items()})
# per word
pw=defaultdict(list)
for h,s,k,w,e in rows:
    if k!="other": pw[w].append(s-bm[int(h)])
out["words"]={w:(len(v),round(st.mean(v),2)) for w,v in pw.items() if len(v)>=15}
print(sorted(out["words"].items(),key=lambda x:-x[1][1]))
# per era (all elements)
pe=defaultdict(list)
for h,s,k,w,e in rows:
    if k!="other": pe[e].append(s-bm[int(h)])
out["era"]={e:(len(v),round(st.mean(v),2)) for e,v in pe.items() if len(v)>=20}
print(out["era"])
json.dump(out,open("results/elemental_vocabulary_s2.json","w"),indent=1)
