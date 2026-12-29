"""heart/soul/eyes conformity: era split and 'possessive + word' cliche-phrase test."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
W={"heart","hearts","soul","souls","eyes","eye"}
POSS={"my","thy","his","her","your","our","their","the","a","of"}
rows=[]
for p in data:
    era=p["metadata"]["era"]; prev=""
    for t in p["tokens"]:
        if t.get("p_newline",0)>=0.9 or not t["token"].strip(): continue
        w=t["token"].strip().lower().strip(".,;:!?\"'()—-")
        rows.append((t["entropy"],t["s2"],w,prev,era)); prev=w
bins=defaultdict(list)
for h,s,*_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    if len(d)<2: return (float('nan'),)*2
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
def rep(name,d):
    lo,hi=ci(d); out[name]=dict(n=len(d),matched=st.mean(d) if d else None,ci=[lo,hi])
    print(f"{name:28s} n={len(d):4d} {st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]" if d else name+" empty")
tgt=[r for r in rows if r[2] in W]
eras=defaultdict(list)
for h,s,w,pv,e in tgt: eras[e].append(s-bm[int(h)])
for e,d in sorted(eras.items(),key=lambda x:-len(x[1])):
    if len(d)>=8: rep("era:"+e,d)
base=defaultdict(list)
for h,s,w,pv,e in rows: base[e].append(s-bm[int(h)])
print("era all-token baseline:",{e:round(st.mean(v),2) for e,v in base.items()})
rep("after possessive/det",[s-bm[int(h)] for h,s,w,pv,e in tgt if pv in POSS])
rep("after other",[s-bm[int(h)] for h,s,w,pv,e in tgt if pv not in POSS])
for pw in ["my","thy","his","her","the"]:
    d=[s-bm[int(h)] for h,s,w,pv,e in tgt if pv==pw]
    if len(d)>=8: rep("prev="+pw,d)
# adjective-modified: prev not in POSS and not function
json.dump(out,open("results/heart_soul_era_phrase.json","w"),indent=1)
