"""Do the grief/joy S2 premiums survive controlling for line-final position?
Matched on (entropy bin x line-final flag)."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
G={"pain/grief":"pain grief sorrow tears weep wept cry cried mourn sad misery".split(),
   "joy/delight":"joy joyful happy glad delight laugh laughed laughter pleasure".split(),
   "love":"love loved loves loving lover lovers beloved".split(),
   "abstract-named (grief,sorrow,joy,pleasure,delight,misery)":"grief sorrow joy pleasure delight misery".split(),
   "concrete-embodied (tears,weep,wept,laugh,laughed,laughter,cry,cried)":"tears weep wept laugh laughed laughter cry cried".split()}
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        fin = ("\n" in nxt) or i+1==len(T)
        rows.append((t["entropy"],t["s2"],clean(t["token"]),fin))
bins=defaultdict(list)
for h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
raw=defaultdict(list)
for h,s,w,f in rows: raw[(int(h))].append(s)
rm={k:st.mean(v) for k,v in raw.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
print("overall line-final share",st.mean(f for *_,f in rows), "mean S2 final vs not:",
      st.mean(s for h,s,w,f in rows if f), st.mean(s for h,s,w,f in rows if not f))
out={}
for g,ws in G.items():
    sel=[r for r in rows if r[2] in ws]
    fin=[r for r in sel if r[3]]
    d_entropy=[s-rm[int(h)] for h,s,w,f in sel]
    d_both=[s-bm[(int(h),f)] for h,s,w,f in sel if (int(h),f) in bm]
    d_mid=[s-bm[(int(h),f)] for h,s,w,f in sel if not f and (int(h),f) in bm]
    d_fin=[s-bm[(int(h),f)] for h,s,w,f in sel if f and (int(h),f) in bm]
    rec={"n":len(sel),"final_share":len(fin)/len(sel)}
    for k,d in [("entropy_only",d_entropy),("entropy+position",d_both),("mid-line",d_mid),("line-final",d_fin)]:
        if len(d)>=8:
            lo,hi=ci(d); rec[k]=(len(d),st.mean(d),lo,hi)
    out[g]=rec
    print(g); [print("   ",k,v if not isinstance(v,tuple) else f"n={v[0]} {v[1]:+.2f} [{v[2]:+.2f},{v[3]:+.2f}]") for k,v in rec.items()]
json.dump(out,open("results/emotion_line_final_s2.json","w"),indent=1)
