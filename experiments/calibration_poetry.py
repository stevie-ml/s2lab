"""Calibration of GPT-2 on poetry: when the model's top-1 confidence is p, how often is top-1 correct?
Reliability bins, ECE, and per-era / per-poet overconfidence. Overconfidence = ambush supply."""
import json, statistics as st
from collections import defaultdict
D=json.load(open('results/corpus_results.json'))
bins=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,1.0001]
B=defaultdict(lambda:[0,0,0.0])
E=defaultdict(lambda:[0,0.0,0.0]); P=defaultdict(lambda:[0,0.0,0.0])
rk=set()
for p in D:
    m=p['metadata']
    for t in p['tokens']:
        if not t.get('alternatives'): continue
        if t['alternatives'][0]['token'].strip()=='' : continue
        c=t['alternatives'][0]['prob']
        hit=1 if t['rank'] in (0,1) and t['prob']>=c-1e-9 else 0
        rk.add(t['rank'])
        for i in range(len(bins)-1):
            if bins[i]<=c<bins[i+1]:
                B[i][0]+=1;B[i][1]+=hit;B[i][2]+=c;break
        for d,k in((E,m['era']),(P,m['author'])):
            d[k][0]+=1;d[k][1]+=hit;d[k][2]+=c
n=sum(v[0] for v in B.values())
rows=[];ece=0
for i in sorted(B):
    k,h,c=B[i];ece+=k/n*abs(h/k-c/k)
    rows.append((f"{bins[i]:.2f}-{min(bins[i+1],1):.2f}",k,c/k,h/k))
def tab(d,mn):
    return sorted([(k,v[0],v[2]/v[0],v[1]/v[0],v[2]/v[0]-v[1]/v[0]) for k,v in d.items() if v[0]>=mn],key=lambda r:r[4])
out={'n':n,'ece':ece,'overall_conf':sum(v[2] for v in B.values())/n,'overall_acc':sum(v[1] for v in B.values())/n,
 'bins':rows,'eras':tab(E,500),'poets':tab(P,1500),'ranks_seen_min':sorted(rk)[:3]}
json.dump(out,open('results/calibration_poetry.json','w'),indent=1)
print(json.dumps({k:out[k] for k in('n','ece','overall_conf','overall_acc','ranks_seen_min')}))
for r in rows:print(r)
print('ERAS');[print(r) for r in out['eras']]
print('POETS lowest/highest gap');[print(r) for r in out['poets'][:6]+out['poets'][-6:]]
