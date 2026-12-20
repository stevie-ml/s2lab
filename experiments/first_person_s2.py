"""
Grammatical person: S2 of pronoun tokens by person (1st sg, 1st pl, 2nd, 3rd), and of the word following them.
Also: do poems dominated by 1st person ("I-poems") differ in mean S2 from poems with none? Bootstrap CIs.
"""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
CL={'1sg':{'i','me','my','mine','myself',"i'm"},'1pl':{'we','us','our','ours','ourselves'},
    '2':{'you','your','yours','thou','thee','thy','thine','ye'},'3':{'he','him','his','she','her','hers','they','them','their','it','its'}}
inv={w:k for k,v in CL.items() for w in v}
own=collections.defaultdict(list); nxt=collections.defaultdict(list); ent=collections.defaultdict(list); bw=collections.defaultdict(list)
poem=[]
for p in d:
    T=p['tokens']; n1=0; nw=0
    for i,t in enumerate(T):
        tok=t['token']
        if not re.fullmatch(r" ?[A-Za-z']+",tok): continue
        nw+=1; w=tok.strip().lower()
        if w not in inv: continue
        c=inv[w]
        if c=='1sg': n1+=1
        own[c].append(t['s2']); ent[c].append(t['entropy']); bw[w].append(t['s2'])
        if i+1<len(T) and '\n' not in T[i+1]['token'] and re.fullmatch(r" [A-Za-z]+",T[i+1]['token']): nxt[c].append(T[i+1]['s2'])
    poem.append((n1/max(nw,1),p['summary']['avg_s2'],p['metadata']['era'],p['metadata']['title']))
m=lambda x:round(float(np.mean(x)),3)
res={'classes':{c:{'n':len(own[c]),'own_s2':m(own[c]),'own_entropy':m(ent[c]),'next_n':len(nxt[c]),'next_s2':m(nxt[c])} for c in CL}}
random.seed(0)
def diff(a,b):
    bs=sorted(np.mean(random.choices(a,k=len(a)))-np.mean(random.choices(b,k=len(b))) for _ in range(1000)); return [round(float(np.mean(a)-np.mean(b)),3),round(bs[25],3),round(bs[975],3)]
res['own_contrasts']={'1sg-3':diff(own['1sg'],own['3']),'2-3':diff(own['2'],own['3']),'1pl-1sg':diff(own['1pl'],own['1sg'])}
res['next_contrasts']={'1sg-3':diff(nxt['1sg'],nxt['3']),'2-3':diff(nxt['2'],nxt['3'])}
res['by_word']={w:[len(v),m(v)] for w,v in sorted(bw.items(),key=lambda x:-len(x[1])) if len(v)>=40}
fr=np.array([x[0] for x in poem]); s=np.array([x[1] for x in poem])
from scipy.stats import spearmanr
r,pv=spearmanr(fr,s); res['poem_level']={'n':len(poem),'spearman_1sg_share_vs_avg_s2':[round(float(r),3),round(float(pv),4)]}
hi=[x[1] for x in poem if x[0]>=0.05]; lo=[x[1] for x in poem if x[0]==0]
res['poem_level'].update({'n_hi(>=5%)':len(hi),'mean_hi':m(hi),'n_zero':len(lo),'mean_zero':m(lo),'diff_hi_zero':diff(hi,lo)})
json.dump(res,open('results/first_person_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
