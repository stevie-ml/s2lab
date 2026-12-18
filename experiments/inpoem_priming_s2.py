"""In-poem priming: when GPT-2's top-1 prediction is a word ALREADY used earlier in the poem (copy/induction pull),
does the poet follow it or break from it? Compare S2, follow rate, and surprisal vs. top-1 novel-to-poem words."""
import json, re, statistics as st
from collections import defaultdict
D=json.load(open('results/corpus_results.json'))
norm=lambda s:re.sub(r'[^a-z]','',s.lower())
R=defaultdict(list); E=defaultdict(lambda:defaultdict(list)); P=defaultdict(lambda:[0,0])
for p in D:
    seen=set(); era=p['metadata']['era']; au=p['metadata']['author']
    for t in p['tokens']:
        w=norm(t['token'])
        alts=t.get('alternatives') or []
        if alts and w and norm(alts[0]['token']):
            top=norm(alts[0]['token']); conf=alts[0]['prob']
            if len(top)>=3:
                cls='primed' if top in seen else 'novel'
                follow=int(top==w)
                R[cls].append((t['s2'],t['surprisal'],follow,conf,t['entropy']))
                E[era][cls].append(t['s2'])
                P[au][0 if cls=='primed' else 1]+=1
        if w: seen.add(w)
def summ(v):
    return dict(n=len(v),s2=st.mean(x[0] for x in v),surp=st.mean(x[1] for x in v),follow=st.mean(x[2] for x in v),conf=st.mean(x[3] for x in v),H=st.mean(x[4] for x in v))
out={k:summ(v) for k,v in R.items()}
# matched on confidence bins
bins=[0,.2,.4,.6,.8,1.01]; m=[]
for i in range(5):
    r={}
    for c in R:
        v=[x for x in R[c] if bins[i]<=x[3]<bins[i+1]]
        if len(v)>30: r[c]=summ(v)
    if len(r)==2: m.append((f"{bins[i]}-{bins[i+1]:.1f}",r))
out['matched']=m
out['era']={e:{c:(len(v),st.mean(v)) for c,v in d.items()} for e,d in E.items() if all(len(d[c])>50 for c in('primed','novel'))}
json.dump(out,open('results/inpoem_priming_s2.json','w'),indent=1)
print(json.dumps({k:out[k] for k in('primed','novel')},indent=1))
for b,r in m: print(b,{c:(r[c]['n'],round(r[c]['follow'],3),round(r[c]['s2'],2)) for c in r})
for e,d in out['era'].items(): print(e,d)
