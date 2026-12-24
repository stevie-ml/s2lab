"""Preterite priming: does the -ed preterite S2 premium decay with the k-th preterite in a poem?
Same filters as ed_participle_s2. Poet-clustered bootstrap; within-poem paired comparison of first vs later."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'need','indeed','speed','seed','weed','breed','bleed','feed','hundred','kindred','naked','wicked','sacred','wretched','beloved','red','bed','shed','sled','hatred','greed','steed','creed','reed','deed','proceed','succeed','exceed','agreed'}
AUX={'was','were','been','be','is','are','am','being','had','has','have','having','get','got'}
rows=[];poemrows=[]
for pi,p in enumerate(d):
    a=p['metadata']['author'];T=p['tokens'];prev=None;k=0;L=[]
    for i,t in enumerate(T):
        if not t['token'].startswith(' '): continue
        w=t['token'].strip().lower();pw=prev
        prev=w if re.fullmatch(r"[a-z]+",w) else None
        if t.get('p_newline',0)>=0.9: continue
        if not re.fullmatch(r"[a-z]+",w) or len(w)<4: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue
        if w.endswith('ed') and w not in NOT and len(w)>=5 and pw not in AUX:
            k+=1;rows.append((a,pi,k,t['s2'],t['entropy'],i/len(T)));L.append(t['s2'])
    if L: poemrows.append((a,pi,L))
base=np.mean([t['s2'] for p in d for t in p['tokens'] if t['token'].startswith(' ') and re.fullmatch(r"[a-z]+",t['token'].strip().lower())])
res={'baseline_s2':round(float(base),2),'n_preterites':len(rows),'n_poems':len(poemrows)}
rng=np.random.default_rng(0)
def ci(sel):
    by=collections.defaultdict(list)
    for r in sel: by[r[0]].append(r[3])
    ks=list(by);m=np.array([np.mean(by[k]) for k in ks]);w=np.array([len(by[k]) for k in ks],float)
    bs=[(m[i]*w[i]).sum()/w[i].sum() for i in (rng.integers(0,len(ks),len(ks)) for _ in range(1000))]
    return [round(float(np.percentile(bs,2.5)),2),round(float(np.percentile(bs,97.5)),2)]
bins=[(1,1),(2,2),(3,3),(4,5),(6,8),(9,99)]
res['by_rank']=[]
for lo,hi in bins:
    s=[r for r in rows if lo<=r[2]<=hi]
    res['by_rank'].append(dict(rank=f'{lo}-{hi}',n=len(s),s2=round(float(np.mean([r[3] for r in s])),2),ent=round(float(np.mean([r[4] for r in s])),2),ci=ci(s)))
# within-poem paired: poems with >=4 preterites; first vs mean of rest
d1=[(np.mean(L[1:])-L[0]) for a,pi,L in poemrows if len(L)>=4]
res['paired_first_vs_rest']=dict(poems=len(d1),mean_diff_rest_minus_first=round(float(np.mean(d1)),2),poems_rest_lower=sum(1 for x in d1 if x<0))
# slope of s2 on log rank, poem-demeaned
xs=[];ys=[]
for a,pi,L in poemrows:
    if len(L)>=4:
        lr=np.log(np.arange(1,len(L)+1));xs+=list(lr-lr.mean());ys+=list(np.array(L)-np.mean(L))
res['within_poem_slope_per_log_rank']=round(float(np.polyfit(xs,ys,1)[0]),2)
# control for position in poem
pos=[(r[5],r[3]) for r in rows]
res['corr_position_s2']=round(float(np.corrcoef(*zip(*pos))[0,1]),3)
json.dump(res,open('results/preterite_priming_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
