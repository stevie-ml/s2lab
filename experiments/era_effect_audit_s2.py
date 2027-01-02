"""Statistical audit: how much of poem-level mean S2 is explained by era vs author vs chance?
Poem-level bootstrap CIs per era, eta^2 with permutation null, and era effect after controlling for log length
and mean entropy. English only, eras with n>=8."""
import json, random, statistics as st, math
from collections import defaultdict
random.seed(0)
D=[p for p in json.load(open("results/corpus_results.json")) if p["metadata"]["language"]=="en"]
def row(p):
    t=[x for x in p["tokens"]]
    return dict(era=p["metadata"]["era"],au=p["metadata"]["author"],s2=p["summary"]["avg_s2"],
                H=p["summary"]["avg_entropy"],S=p["summary"]["avg_surprisal"],n=len(t))
R=[row(p) for p in D]
by=defaultdict(list)
for r in R: by[r["era"]].append(r)
eras={e:v for e,v in by.items() if len(v)>=8}
def eta2(groups):
    allv=[x for g in groups for x in g]; m=st.mean(allv)
    ssb=sum(len(g)*(st.mean(g)-m)**2 for g in groups); sst=sum((x-m)**2 for x in allv)
    return ssb/sst
def perm(key,vals_groups,B=2000):
    obs=eta2(vals_groups); sizes=[len(g) for g in vals_groups]; pool=[x for g in vals_groups for x in g]; c=0
    for _ in range(B):
        random.shuffle(pool); i=0; gs=[]
        for s in sizes: gs.append(pool[i:i+s]); i+=s
        c+= eta2(gs)>=obs
    return obs,(c+1)/(B+1)
out={"eras":{}}
for e,v in sorted(eras.items(),key=lambda kv:-st.mean(r["s2"] for r in kv[1])):
    xs=[r["s2"] for r in v]
    bs=sorted(st.mean(random.choices(xs,k=len(xs))) for _ in range(2000))
    out["eras"][e]=dict(n=len(v),mean=round(st.mean(xs),3),lo=round(bs[50],3),hi=round(bs[1949],3),
                        H=round(st.mean(r["H"] for r in v),2),S=round(st.mean(r["S"] for r in v),2))
for name,k in [("s2","s2"),("entropy","H"),("surprisal","S")]:
    o,p=perm(k,[[r[k] for r in v] for v in eras.values()]); out[f"eta2_era_{name}"]=dict(eta2=round(o,4),perm_p=round(p,4))
# author effect (authors with >=3 poems)
au=defaultdict(list)
for r in R: au[r["au"]].append(r)
au={a:v for a,v in au.items() if len(v)>=3}
o,p=perm("s2",[[r["s2"] for r in v] for v in au.values()]); out["eta2_author_s2"]=dict(eta2=round(o,4),perm_p=round(p,4),n_authors=len(au),n_poems=sum(len(v) for v in au.values()))
# within-era: authors nested (authors in eras w/ >=3-poem authors): does author explain beyond era?
def resid_by_era(rs):
    res=[]
    for r in rs: res.append((r["au"],r["s2"]-st.mean(x["s2"] for x in by[r["era"]])))
    return res
rr=defaultdict(list)
for a,x in resid_by_era([r for v in au.values() for r in v]): rr[a].append(x)
o,p=perm("s2",list(rr.values())); out["eta2_author_within_era_s2"]=dict(eta2=round(o,4),perm_p=round(p,4))
# OLS: s2 ~ log n + H
import numpy as np
X=np.array([[1,math.log(r["n"]),r["H"]] for r in R]); y=np.array([r["s2"] for r in R])
b=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@b
out["ols_s2_on_logn_H"]=dict(coef=[round(float(c),3) for c in b],r2=round(1-res.var()/y.var(),3))
g=defaultdict(list)
for r,e in zip(R,res): g[r["era"]].append(e)
ge={e:v for e,v in g.items() if len(v)>=8}
o,p=perm("res",list(ge.values())); out["eta2_era_residual_after_logn_H"]=dict(eta2=round(o,4),perm_p=round(p,4))
# rank stability: fraction of bootstraps where era ordering top/bottom holds
names=list(eras); top=defaultdict(int); bot=defaultdict(int)
for _ in range(2000):
    m={e:st.mean(random.choices([r["s2"] for r in v],k=len(v))) for e,v in eras.items()}
    top[max(m,key=m.get)]+=1; bot[min(m,key=m.get)]+=1
out["top_era_freq"]={k:v/2000 for k,v in sorted(top.items(),key=lambda x:-x[1])[:4]}
out["bottom_era_freq"]={k:v/2000 for k,v in sorted(bot.items(),key=lambda x:-x[1])[:4]}
print(json.dumps(out,indent=1)); json.dump(out,open("results/era_effect_audit_s2.json","w"),indent=1)
