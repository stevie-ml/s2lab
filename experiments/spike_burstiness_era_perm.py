"""Follow-up to spike_burstiness: per-era permutation test of (B - shuffle-null B), at thresholds 3/5/8 bits.
Per poem: excess = B_obs - mean B over 200 within-poem shuffles. Era test: sign-flip-free permutation by
comparing era mean excess to mean excess of same-size random poem subsets (5000 draws)."""
import json, random, statistics as st
from collections import defaultdict
random.seed(1)
D=json.load(open('results/corpus_results.json'))
def burst(f):
    idx=[i for i,x in enumerate(f) if x]; iv=[b-a for a,b in zip(idx,idx[1:])]
    if len(iv)<4: return None
    m,s=st.mean(iv),st.pstdev(iv); return (s-m)/(s+m)
out={}
for T in (3,5,8):
    rows=[]
    for p in D:
        s=[t['s2'] for t in p['tokens']]
        if len(s)<40: continue
        f=[x>T for x in s]; b=burst(f)
        if b is None: continue
        nb=[]
        for _ in range(200):
            g=f[:];random.shuffle(g);x=burst(g)
            if x is not None: nb.append(x)
        if len(nb)<100: continue
        sd=st.pstdev(nb) or 1e-9
        rows.append((p['metadata'].get('era'),b-st.mean(nb),(b-st.mean(nb))/sd))
    ex=[r[1] for r in rows]; allm=st.mean(ex)
    res={'n':len(rows),'mean_excess':allm,'mean_z':st.mean(r[2] for r in rows)}
    E=defaultdict(list)
    for e,x,z in rows: E[e].append(x)
    era={}
    for e,v in E.items():
        if len(v)<8: continue
        m=st.mean(v); k=len(v)
        draws=[st.mean(random.sample(ex,k)) for _ in range(5000)]
        p=sum(abs(d-allm)>=abs(m-allm) for d in draws)/5000
        era[e]=dict(n=k,excess=round(m,3),p=round(p,4))
    res['era']=era; out[T]=res
json.dump(out,open('results/spike_burstiness_era_perm.json','w'),indent=1)
for T,r in out.items():
    print(T,r['n'],round(r['mean_excess'],3),round(r['mean_z'],2))
    for e,v in sorted(r['era'].items(),key=lambda kv:kv[1]['p']): print('  ',e,v)
