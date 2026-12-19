"""
Reduplicative constructions: 'X and X' (on and on, more and more), 'X after X', 'X by X', 'X upon X', 'X to X',
and bare doubling 'X X' ('no no', 'oh oh'). Compare S2/surprisal of the 2nd X vs 1st X, vs frame word, vs matched
non-reduplicated controls (same frame 'A and B', A!=B, B content word). Words with p_newline>=0.9 skipped.
Question: once the frame 'X and' is set, does GPT-2 predict the echo (S2 negative / low surprisal)? Does the poet ever break it?
"""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
FR={'and','after','by','upon','to','on','over','within','from','in','for','than','with'}
rd=collections.defaultdict(list); ct=collections.defaultdict(list); ex=collections.Counter(); first=[]
def words(T):
    out=[]
    for i,t in enumerate(T):
        tok=t['token']
        if '\n' in tok or t.get('p_newline',0)>=0.9: out.append(None); continue
        w=tok.strip().lower()
        out.append((w,t) if re.fullmatch(r"[a-z]+",w) and tok.startswith(' ') else None)
    return out
for p in d:
    W=words(p['tokens'])
    for i in range(2,len(W)):
        a,f,b=W[i-2],W[i-1],W[i]
        if not(a and f and b) or f[0] not in FR or len(a[0])<3: continue
        key=f[0]
        if a[0]==b[0]:
            rd[key].append((b[1]['s2'],b[1]['surprisal'],b[1]['entropy'],a[1]['s2'])); ex[a[0]+' '+f[0]+' '+b[0]]+=1; first.append(a[1]['s2'])
        else: ct[key].append((b[1]['s2'],b[1]['surprisal'],b[1]['entropy']))
m=lambda x:round(float(np.mean(x)),3)
res={'first_X_s2':m(first),'n_total':len(first),'by_frame':{}}
for k in rd:
    if len(rd[k])>=5:
        res['by_frame'][k]={'n':len(rd[k]),'echo_s2':m([x[0] for x in rd[k]]),'echo_surprisal':m([x[1] for x in rd[k]]),'echo_entropy':m([x[2] for x in rd[k]]),
          'first_s2':m([x[3] for x in rd[k]]),'ctrl_n':len(ct[k]),'ctrl_s2':m([x[0] for x in ct[k]]),'ctrl_surprisal':m([x[1] for x in ct[k]])}
allr=[x for v in rd.values() for x in v]; allc=[x for v in ct.values() for x in v]
res['all']={'echo_s2':m([x[0] for x in allr]),'echo_surprisal':m([x[1] for x in allr]),'ctrl_s2':m([x[0] for x in allc]),'ctrl_surprisal':m([x[1] for x in allc]),
  'echo_share_s2_gt2':m([x[0]>2 for x in allr]),'ctrl_share_s2_gt2':m([x[0]>2 for x in allc]),'echo_n':len(allr),'ctrl_n':len(allc)}
# bootstrap diff
random.seed(0);e=[x[0] for x in allr];c=[x[0] for x in allc]
bs=sorted(np.mean(random.choices(e,k=len(e)))-np.mean(random.choices(c,k=2000)) for _ in range(1000))
res['diff_ci95']=[round(bs[25],3),round(bs[975],3)]
res['top']=ex.most_common(15)
json.dump(res,open('results/reduplication_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
