"""Spike burstiness: are high-S2 tokens clustered or evenly spaced vs a random baseline?
Spike = s2 > 5 bits. Burstiness B=(sigma-mu)/(sigma+mu) of inter-spike intervals (Goh & Barabasi).
B>0 bursty, B~0 Poisson, B<0 regular. Also Fano factor of spike counts in 10-token windows,
and shuffle null (permute token order within each poem)."""
import json, random, statistics as st
from collections import defaultdict
random.seed(0)
D=json.load(open('results/corpus_results.json'))
T=5.0
def isi(flags):
    idx=[i for i,f in enumerate(flags) if f]
    return [b-a for a,b in zip(idx,idx[1:])]
def burst(iv):
    if len(iv)<4: return None
    m,s=st.mean(iv),st.pstdev(iv)
    return (s-m)/(s+m) if s+m else None
def fano(flags,w=10):
    c=[sum(flags[i:i+w]) for i in range(0,len(flags)-w+1,w)]
    if len(c)<3 or st.mean(c)==0: return None
    return st.pvariance(c)/st.mean(c)
rows=[]
for p in D:
    s=[t['s2'] for t in p['tokens']]
    if len(s)<40: continue
    f=[x>T for x in s]
    b=burst(isi(f)); fa=fano(f)
    nb=[];nf=[]
    for _ in range(20):
        g=f[:];random.shuffle(g)
        x=burst(isi(g)); y=fano(g)
        if x is not None: nb.append(x)
        if y is not None: nf.append(y)
    if b is None or fa is None or not nb or not nf: continue
    rows.append(dict(title=p['metadata']['title'],author=p['metadata']['author'],era=p['metadata'].get('era'),
      n=len(s),nsp=sum(f),B=b,B_null=st.mean(nb),F=fa,F_null=st.mean(nf)))
out={'n_poems':len(rows),'threshold':T,
 'mean_B':st.mean(r['B'] for r in rows),'mean_B_null':st.mean(r['B_null'] for r in rows),
 'mean_F':st.mean(r['F'] for r in rows),'mean_F_null':st.mean(r['F_null'] for r in rows),
 'frac_B_above_null':sum(r['B']>r['B_null'] for r in rows)/len(rows)}
E=defaultdict(list)
for r in rows: E[r['era']].append(r)
out['by_era']={e:dict(n=len(v),B=st.mean(x['B'] for x in v),F=st.mean(x['F'] for x in v),B_null=st.mean(x['B_null'] for x in v)) for e,v in E.items() if len(v)>=5}
rs=sorted(rows,key=lambda r:r['B'])
out['most_regular']=[(r['title'],r['author'],round(r['B'],2)) for r in rs[:8]]
out['most_bursty']=[(r['title'],r['author'],round(r['B'],2)) for r in rs[-8:]]
# length confound
import math
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b);return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
out['corr_B_len']=corr([r['B'] for r in rows],[r['n'] for r in rows])
out['corr_B_spikerate']=corr([r['B'] for r in rows],[r['nsp']/r['n'] for r in rows])
json.dump(out,open('results/spike_burstiness.json','w'),indent=1)
print(json.dumps(out,indent=1))
