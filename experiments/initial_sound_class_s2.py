"""Word-initial sound class (plosive/fricative/nasal/liquid-glide/vowel) vs S2.
Hypothesis: onset phonology is orthogonal to semantics, so S2 should be flat across classes; any deviation
signals lexical-frequency confounds (e.g. 'th' function words) rather than sound-symbolic choice."""
import json, re, numpy as np, collections
from scipy import stats
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
def cls(w):
    for pre,c in [('th','fricative_th'),('sh','fricative'),('ch','affricate'),('wh','glide'),('ph','fricative'),('kn','nasal'),('wr','liquid'),('ps','fricative'),('qu','plosive')]:
        if w.startswith(pre): return c
    f=w[0]
    if f in 'aeiou': return 'vowel'
    if f in 'pbtdkgc': return 'plosive'
    if f in 'fvszh': return 'fricative'
    if f in 'mn': return 'nasal'
    if f in 'lrwyj': return 'liquid_glide'
    return None
by=collections.defaultdict(list); fw=collections.defaultdict(list); allc=[]; era=collections.defaultdict(lambda:collections.defaultdict(list))
for p in d:
    e=p['metadata']['era']
    for t in p['tokens']:
        if not t['token'].startswith(' '): continue
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w): continue
        c=cls(w)
        if not c: continue
        allc.append(t['s2']); by[c].append((t['s2'],t['surprisal'],t['entropy'],len(w))); era[c][e].append(t['s2'])
        if t['prob']>0.0: fw[c].append(t['rank']==0)
base=np.array(allc); m=lambda x:round(float(np.mean(x)),3)
res={'n_all':len(allc),'base_s2':m(base),'classes':{}}
for c,rs in by.items():
    a=np.array(rs); pv=stats.mannwhitneyu(a[:,0],base)[1]
    res['classes'][c]=dict(n=len(a),s2=m(a[:,0]),sur=m(a[:,1]),ent=m(a[:,2]),mean_len=m(a[:,3]),top1=m(fw[c]),p=float(f'{pv:.2g}'))
groups=[np.array(v)[:,0] for v in by.values()]
res['kruskal_p']=float(f'{stats.kruskal(*groups)[1]:.2g}')
# length-controlled: residualize s2 on word length
X=np.concatenate([np.array(v)[:,3] for v in by.values()]); Y=np.concatenate([np.array(v)[:,0] for v in by.values()])
b=np.polyfit(X,Y,1); res['len_slope']=round(float(b[0]),3)
res['resid']={}
for c,v in by.items():
    a=np.array(v); res['resid'][c]=m(a[:,0]-(b[0]*a[:,3]+b[1]))
res['by_era']={c:{e:[len(v),m(v)] for e,v in ev.items() if len(v)>=100} for c,ev in era.items()}
json.dump(res,open('results/initial_sound_class_s2.json','w'),indent=1)
print(json.dumps({k:res[k] for k in ['n_all','base_s2','kruskal_p','len_slope','classes','resid']},indent=1)); print(json.dumps(res['by_era'])[:1500])
