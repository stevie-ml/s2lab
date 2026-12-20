"""
Genitive constructions: 'X of Y' (of-genitive) vs "X's Y" (Saxon genitive) vs "the Y of X".
S2 of the word after 'of' vs after "'s", vs after other prepositions (in, on, with, from, to, by, for) as baseline.
Also S2 of the 's/of token itself. Bootstrap CIs; by-era split.
"""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
BASE={'in','on','with','from','to','by','for','at','upon','through'}
A=re.compile(r" [A-Za-z]+")
g=collections.defaultdict(lambda:{'tok':[],'nxt':[],'ent':[]}); era=collections.defaultdict(lambda:collections.defaultdict(list))
for p in d:
    T=p['tokens']; e=p['metadata']['era']
    for i in range(len(T)-1):
        t,n=T[i],T[i+1]
        if '\n' in t['token'] or '\n' in n['token'] or t.get('p_newline',0)>=0.9: continue
        w=t['token']; cls=None
        if w==' of': cls='of'
        elif w.strip().lower() in BASE and w.startswith(' '): cls='other_prep'
        elif w in ("'s","’s") : cls='saxon_s'
        if not cls: continue
        nxt=n
        if cls=='saxon_s':
            if i+1>=len(T): continue
        if not A.fullmatch(nxt['token']): continue
        g[cls]['tok'].append(t['s2']); g[cls]['nxt'].append(nxt['s2']); g[cls]['ent'].append(nxt['entropy']); era[cls][e].append(nxt['s2'])
m=lambda x:round(float(np.mean(x)),3)
res={c:{'n':len(v['nxt']),'tok_s2':m(v['tok']) ,'next_s2':m(v['nxt']),'next_ent':m(v['ent']),'next_gt2':m([x>2 for x in v['nxt']])} for c,v in g.items()}
random.seed(0)
def diff(a,b):
    bs=sorted(np.mean(random.choices(a,k=len(a)))-np.mean(random.choices(b,k=len(b))) for _ in range(1000)); return [round(float(np.mean(a)-np.mean(b)),3),round(bs[25],3),round(bs[975],3)]
res['contrast_of_minus_other_prep']=diff(g['of']['nxt'],g['other_prep']['nxt'])
if g['saxon_s']['nxt']: res['contrast_s_minus_of']=diff(g['saxon_s']['nxt'],g['of']['nxt'])
res['by_era']={c:{e:[len(v),m(v)] for e,v in era[c].items() if len(v)>=25} for c in era}
json.dump(res,open('results/genitive_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
