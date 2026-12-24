"""Is within-poem rank decay general? Compare -ing adjuncts, -ly adverbs, -ed preterites (k-th occurrence in poem).
Filters as preterite_priming_s2 (English, non-control, p_newline<0.9, len>=5, no mid-word split)."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT_ED={'need','indeed','speed','seed','weed','breed','bleed','feed','hundred','kindred','naked','wicked','sacred','wretched','beloved','red','bed','shed','sled','hatred','greed','steed','creed','reed','deed','proceed','succeed','exceed','agreed'}
NOT_ING={'thing','something','nothing','everything','anything','morning','evening','spring','king','ring','sing','bring','wing','string','swing','sting','during','ceiling','darling','building','being','wedding','feeling','blessing','offering','meaning','beginning','ending','lightning','sling','fling','cling','wring'}
NOT_LY={'only','family','early','holy','lily','belly','fly','july','reply','supply','rely','apply','ally','bully','jelly','lonely','lovely','friendly','silly','ugly','daily','likely','lively','deadly','costly','kindly','curly','surly','hilly','italy','butterfly','multiply'}
AUX={'was','were','been','be','is','are','am','being','had','has','have','having','get','got'}
cats={'ed':[], 'ing':[], 'ly':[]}
for pi,p in enumerate(d):
    a=p['metadata']['author'];T=p['tokens'];prev=None;k=dict(ed=0,ing=0,ly=0)
    for i,t in enumerate(T):
        if not t['token'].startswith(' '): continue
        w=t['token'].strip().lower();pw=prev
        prev=w if re.fullmatch(r"[a-z]+",w) else None
        if t.get('p_newline',0)>=0.9 or not re.fullmatch(r"[a-z]+",w) or len(w)<5: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue
        c=None
        if w.endswith('ed') and w not in NOT_ED and pw not in AUX: c='ed'
        elif w.endswith('ing') and w not in NOT_ING and pw not in AUX: c='ing'
        elif w.endswith('ly') and w not in NOT_LY: c='ly'
        if c: k[c]+=1;cats[c].append((a,pi,k[c],t['s2'],t['entropy']))
rng=np.random.default_rng(0)
def ci(sel):
    by=collections.defaultdict(list)
    for r in sel: by[r[0]].append(r[3])
    ks=list(by);m=np.array([np.mean(by[x]) for x in ks]);w=np.array([len(by[x]) for x in ks],float)
    bs=[(m[i]*w[i]).sum()/w[i].sum() for i in (rng.integers(0,len(ks),len(ks)) for _ in range(1000))]
    return [round(float(np.percentile(bs,2.5)),2),round(float(np.percentile(bs,97.5)),2)]
res={}
bins=[(1,1),(2,2),(3,3),(4,5),(6,99)]
for c,rows in cats.items():
    r={'n':len(rows),'by_rank':[]}
    for lo,hi in bins:
        s=[x for x in rows if lo<=x[2]<=hi]
        if s: r['by_rank'].append(dict(rank=f'{lo}-{hi}',n=len(s),s2=round(float(np.mean([x[3] for x in s])),2),ent=round(float(np.mean([x[4] for x in s])),2),ci=ci(s)))
    byp=collections.defaultdict(list)
    for x in rows: byp[x[1]].append(x[3])
    xs=[];ys=[];d1=[]
    for L in byp.values():
        if len(L)>=4:
            lr=np.log(np.arange(1,len(L)+1));xs+=list(lr-lr.mean());ys+=list(np.array(L)-np.mean(L));d1.append(np.mean(L[1:])-L[0])
    r['poems_ge4']=len(d1);r['slope_per_log_rank']=round(float(np.polyfit(xs,ys,1)[0]),2) if xs else None
    r['mean_rest_minus_first']=round(float(np.mean(d1)),2) if d1 else None;r['poems_decay']=sum(1 for x in d1 if x<0)
    # poem-level bootstrap of slope
    ids=[L for L in byp.values() if len(L)>=4];sl=[]
    for _ in range(1000):
        X=[];Y=[]
        for j in rng.integers(0,len(ids),len(ids)):
            L=ids[j];lr=np.log(np.arange(1,len(L)+1));X+=list(lr-lr.mean());Y+=list(np.array(L)-np.mean(L))
        sl.append(np.polyfit(X,Y,1)[0])
    r['slope_ci']=[round(float(np.percentile(sl,2.5)),2),round(float(np.percentile(sl,97.5)),2)] if ids else None
    res[c]=r
json.dump(res,open('results/decay_ing_ly_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
