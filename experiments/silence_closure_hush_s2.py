"""Silence follow-up: (1) drop 'still', (2) position in poem (closure), (3) 'hush' effect on next-token entropy."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
SIL="silence silent silently hush hushed stillness quiet quietly mute dumb soundless".split()
rows=[]  # (H,s2,is_sil,relpos,nextH,word)
for p in data:
    T=[t for t in p["tokens"] if t.get("p_newline",0)<0.9 and t["token"].strip()!=""]
    n=len(T)
    for i,t in enumerate(T):
        w=t["token"].strip().lower()
        rows.append((t["entropy"],t["s2"],w in SIL,i/max(n-1,1),T[i+1]["entropy"] if i+1<n else None,w))
bins=defaultdict(list)
for h,s,*_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
hb=defaultdict(list)
for h,_,_,_,nh,_ in rows:
    pass
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
sil=[r for r in rows if r[2]]
d=[r[1]-bm[int(r[0])] for r in sil]; lo,hi=ci(d)
out={"n_sil":len(sil),"matched":st.mean(d),"ci":[lo,hi]}
print("silence w/o still",len(sil),round(st.mean(d),2),round(lo,2),round(hi,2))
# position terciles / final decile
pos={}
for name,f in [("first third",lambda x:x<1/3),("middle",lambda x:1/3<=x<2/3),("last third",lambda x:x>=2/3),("last 10%",lambda x:x>=0.9)]:
    rs=[r for r in sil if f(r[3])]
    if len(rs)>=5:
        dd=[r[1]-bm[int(r[0])] for r in rs]; pos[name]=dict(n=len(rs),matched=st.mean(dd),share=len(rs)/len(sil))
        print(name,pos[name])
base={n:sum(1 for r in rows if f(r[3]))/len(rows) for n,f in [("last third",lambda x:x>=2/3),("last 10%",lambda x:x>=0.9)]}
out["pos"]=pos; out["base_share"]=base; print("baseline share",base)
# hush: next-token entropy after silence word vs after tokens of same-entropy bin
nx=[(r[0],r[4]) for r in rows if r[2] and r[4] is not None]
allpairs=defaultdict(list)
for i,r in enumerate(rows[:-1]):
    if r[4] is not None: allpairs[int(r[0])].append(r[4])
dh=[nh-st.mean(allpairs[int(h)]) for h,nh in nx]; lo,hi=ci(dh)
out["hush"]=dict(n=len(dh),next_H_diff=st.mean(dh),ci=[lo,hi]); print("hush next-H diff",round(st.mean(dh),2),round(lo,2),round(hi,2))
json.dump(out,open("results/silence_closure_hush_s2.json","w"),indent=1)
