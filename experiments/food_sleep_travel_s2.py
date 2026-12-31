"""Food/drink, sleep/dream, and travel/motion vocabulary: matched S2 premium
(entropy bin x line-final control), with per-group top words and era-free bootstrap CI."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
G={"food/drink":"bread wine milk honey apple apples salt meat fruit cup feast hunger hungry eat ate drink drank".split(),
   "sleep/dream":"sleep slept sleeping dream dreams dreamed dreaming asleep awake wake woke bed pillow slumber".split(),
   "travel/motion":"road roads journey travel traveled walk walked walking wander wandered ride rode ship train bridge path".split(),
   "clothing/cloth":"dress coat shirt shoes hat gown robe cloak veil silk cloth wool".split()}
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        rows.append((t["entropy"],t["s2"],clean(t["token"]),("\n" in nxt) or i+1==len(T)))
bins=defaultdict(list)
for h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
for g,ws in G.items():
    sel=[r for r in rows if r[2] in ws and (int(r[0]),r[3]) in bm]
    d=[s-bm[(int(h),f)] for h,s,w,f in sel]
    lo,hi=ci(d); per=defaultdict(list)
    for (h,s,w,f),x in zip(sel,d): per[w].append(x)
    top=sorted(((w,len(v),st.mean(v)) for w,v in per.items() if len(v)>=8),key=lambda x:-x[2])
    out[g]={"n":len(d),"mean":st.mean(d),"ci":[lo,hi],"final_share":st.mean(f for *_,f in sel),"words":top}
    print(f"{g}: n={len(d)} {st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}] final={out[g]['final_share']:.2f}")
    for w,n,m in top: print(f"    {w:10s} n={n:3d} {m:+.2f}")
json.dump(out,open("results/food_sleep_travel_s2.json","w"),indent=1)
