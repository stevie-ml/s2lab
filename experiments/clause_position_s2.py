"""Clause position: S2 vs distance (in words) since last clause-delimiting punctuation (, ; : - . ! ? or newline)."""
import json,re,numpy as np,collections
from scipy import stats
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
DEL=set(',;:.!?—–-')
by=collections.defaultdict(list); byk={}
for p in d:
    k=0; seen=False; prevdelim=None
    for t in p['tokens']:
        tk=t['token']
        if '\n' in tk or (tk.strip() and all(c in DEL for c in tk.strip())):
            k=0; prevdelim='nl' if '\n' in tk else tk.strip()[0]; continue
        if not tk.startswith(' ') or not re.fullmatch(r"[A-Za-z']+",tk.strip()): k+=0; continue
        k+=1
        b=min(k,9)
        by[b].append((t['s2'],t['surprisal'],t['entropy']))
        byk.setdefault(prevdelim,[]).append((k==1,t['s2']))
res={'n':sum(len(v) for v in by.values()),'by_pos':{}}
for b in sorted(by):
    a=np.array(by[b]); res['by_pos'][str(b)]=dict(n=len(a),s2=round(a[:,0].mean(),3),sur=round(a[:,1].mean(),3),ent=round(a[:,2].mean(),3))
res['first_word_after']={}
for dl,v in byk.items():
    f=[s for ok,s in v if ok]
    if len(f)>=100: res['first_word_after'][dl]=dict(n=len(f),s2=round(float(np.mean(f)),3))
allp=[(i,s) for i,vs in by.items() for s,_,_ in vs]
r=stats.spearmanr([i for i,_ in allp],[s for _,s in allp]); res['spearman_pos_s2']=[round(r[0],4),float(f'{r[1]:.2g}')]
json.dump(res,open('results/clause_position_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
