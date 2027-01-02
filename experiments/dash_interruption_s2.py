"""Dash interruption: S2 of the dash token itself, the token right after it, vs after comma/semicolon/period. Per-author dash rate and era rate."""
import json, statistics as st, re
from collections import defaultdict
D=[p for p in json.load(open("results/corpus_results.json")) if p["metadata"]["language"]=="en"]
DASH=re.compile(r"^\s*(—|–|--|-)\s*$"); 
def kind(s):
    s=s.strip()
    if s in("—","–","--"): return "dash"
    if s==",": return "comma"
    if s==";": return "semi"
    if s==":": return "colon"
    if s in(".","!","?"): return "end"
    return None
after=defaultdict(list); at=defaultdict(list); ent=defaultdict(list); pd=defaultdict(list); rate={}
eraR=defaultdict(list); auR=defaultdict(list)
for p in D:
    T=[t for t in p["tokens"] if t["token"].strip()!=""]
    nd=0
    for i,t in enumerate(T):
        k=kind(t["token"])
        if not k: continue
        at[k].append(t["s2"]); pd[k].append(t["prob"])
        if k=="dash": nd+=1
        if i+1<len(T) and kind(T[i+1]["token"]) is None:
            after[k].append(T[i+1]["s2"]); ent[k].append(T[i+1]["entropy"])
    r=nd/max(len(T),1)*100; eraR[p["metadata"]["era"]].append(r); auR[p["metadata"]["author"]].append(r)
m=lambda v:round(st.mean(v),3)
out=dict(n={k:len(v) for k,v in at.items()},
 s2_at={k:m(v) for k,v in at.items()}, p_at={k:m(v) for k,v in pd.items()},
 s2_next_word={k:m(v) for k,v in after.items()}, n_next={k:len(v) for k,v in after.items()},
 entropy_next_word={k:m(v) for k,v in ent.items()},
 era_dash_per100=sorted([(e,len(v),round(st.mean(v),3)) for e,v in eraR.items() if len(v)>=8],key=lambda x:-x[2]),
 author_dash_per100=sorted([(a,len(v),round(st.mean(v),3)) for a,v in auR.items() if len(v)>=4],key=lambda x:-x[2])[:8])
# effect sizes dash vs comma next-word
import numpy as np
a,b=np.array(after["dash"]),np.array(after["comma"])
out["next_word_diff_dash_minus_comma"]=round(float(a.mean()-b.mean()),3)
out["boot_ci"]=[round(float(x),3) for x in np.percentile([np.random.choice(a,len(a)).mean()-np.random.choice(b,len(b)).mean() for _ in range(1000)],[2.5,97.5])]
print(json.dumps(out,indent=1)); json.dump(out,open("results/dash_interruption_s2.json","w"),indent=1)
