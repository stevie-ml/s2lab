"""Inner-life vocabulary (soul/heart/dream/mind/memory/thought) matched S2 premium."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
GROUPS={
 "soul/spirit":"soul souls spirit spirits ghost".split(),
 "heart/breast":"heart hearts breast bosom".split(),
 "dream/sleep":"dream dreams dreamed dreaming sleep sleeping asleep slumber".split(),
 "mind/thought":"mind minds thought thoughts thinking think".split(),
 "memory":"memory memories remember remembered forget forgot forgotten".split(),
 "eye/seeing":"eye eyes see saw seen look looked".split(),
}
rows=[]
for p in data:
    T=[t for t in p["tokens"] if t.get("p_newline",0)<0.9 and t["token"].strip()!=""]
    for t in T: rows.append((t["entropy"],t["s2"],t["token"].strip().lower().strip(".,;:!?\"'()—-")))
bins=defaultdict(list)
for h,s,_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
for g,ws in GROUPS.items():
    d=[s-bm[int(h)] for h,s,w in rows if w in ws]
    if len(d)<10: continue
    lo,hi=ci(d); out[g]=dict(n=len(d),matched=st.mean(d),ci=[lo,hi])
    print(f"{g:14s} n={len(d):4d} matched={st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]")
    per={}
    for w in ws:
        dd=[s-bm[int(h)] for h,s,x in rows if x==w]
        if len(dd)>=8: per[w]=(len(dd),round(st.mean(dd),2))
    out[g]["words"]=per; print("   ",per)
allw=[w for ws in GROUPS.values() for w in ws]
d=[s-bm[int(h)] for h,s,w in rows if w in allw]; lo,hi=ci(d)
out["ALL"]=dict(n=len(d),matched=st.mean(d),ci=[lo,hi]); print("ALL",len(d),round(st.mean(d),2),round(lo,2),round(hi,2))
json.dump(out,open("results/inner_life_vocab_s2.json","w"),indent=1)
