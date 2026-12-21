"""Vocabulary richness (type-token ratio) vs S2 at poem level and by poet/era.
Length-controlled: MATTR (window 50) and TTR on first 50 words; partial correlation controlling log length."""
import json, re, numpy as np, collections
from scipy import stats
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
def words(p):
    s=''.join(t['token'] for t in p['tokens']); return re.findall(r"[a-z']+",s.lower())
def mattr(w,k=50):
    if len(w)<k: return None
    return float(np.mean([len(set(w[i:i+k]))/k for i in range(len(w)-k+1)]))
rows=[]
for p in d:
    w=words(p); m=mattr(w)
    if m is None: continue
    s=p['summary']; ts=[t['s2'] for t in p['tokens']]
    rows.append(dict(a=p['metadata']['author'],e=p['metadata']['era'],n=len(w),m=m,s2=s['avg_s2'],sd=s['std_s2'],pos=s['pos_s2_ratio'],ent=s['avg_entropy'],sur=s['avg_surprisal'],
      hi=float(np.mean([x>2 for x in ts]))))
M=np.array([r['m'] for r in rows]); L=np.log([r['n'] for r in rows])
def resid(y,x): b=np.polyfit(x,y,1); return y-np.polyval(b,x)
res={'n_poems':len(rows)}
for k in ['s2','sd','pos','ent','sur','hi']:
    y=np.array([r[k] for r in rows])
    r,pv=stats.spearmanr(M,y); pr,pp=stats.pearsonr(resid(M,L),resid(y,L))
    res[k]={'spearman':round(r,3),'p':float(f'{pv:.2g}'),'partial_r_ctrl_len':round(pr,3),'partial_p':float(f'{pp:.2g}')}
# by era
res['by_era']={}
for e in sorted({r['e'] for r in rows}):
    x=[r for r in rows if r['e']==e]
    if len(x)>=8: res['by_era'][e]={'n':len(x),'mattr':round(np.mean([r['m'] for r in x]),3),'s2':round(np.mean([r['s2'] for r in x]),3),'rho':round(stats.spearmanr([r['m'] for r in x],[r['s2'] for r in x])[0],3)}
# poet-level
ap=collections.defaultdict(list)
for r in rows: ap[r['a']].append(r)
pl=[(a,len(v),np.mean([r['m'] for r in v]),np.mean([r['s2'] for r in v]),np.mean([r['sur'] for r in v])) for a,v in ap.items() if len(v)>=4]
res['poets_n']=len(pl)
res['poet_rho_s2']=[round(x,3) for x in stats.spearmanr([p[2] for p in pl],[p[3] for p in pl])]
res['poet_rho_surprisal']=[round(x,3) for x in stats.spearmanr([p[2] for p in pl],[p[4] for p in pl])]
pl.sort(key=lambda x:x[2]); res['lowest_mattr']=[(a,n,round(m,3),round(s,2)) for a,n,m,s,_ in pl[:6]]; res['highest_mattr']=[(a,n,round(m,3),round(s,2)) for a,n,m,s,_ in pl[-6:]]
# quartile table
q=np.quantile(M,[.25,.5,.75]); b=np.digitize(M,q)
res['quartiles']=[{'q':i+1,'n':int((b==i).sum()),'mattr':round(M[b==i].mean(),3),'s2':round(np.mean([r['s2'] for r,bb in zip(rows,b) if bb==i]),3),'surprisal':round(np.mean([r['sur'] for r,bb in zip(rows,b) if bb==i]),3),'entropy':round(np.mean([r['ent'] for r,bb in zip(rows,b) if bb==i]),3)} for i in range(4)]
json.dump(res,open('results/ttr_vs_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
