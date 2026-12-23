"""-ly adverbs vs S2: do manner adverbs carry a premium? Filter p_newline>=0.9, exclude control, poet-level bootstrap,
control = same-poet matched baseline of other alphabetic word-initial content tokens (len>=4, not -ly)."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'only','family','early','lonely','lovely','holy','fly','july','italy','belly','jelly','silly','ugly','lily','rely','reply','supply','apply','ally','bully','curly','friendly','lively','deadly','daily','likely','lowly','kindly','heavenly','earthly','worldly','manly','womanly','orderly','elderly','timely','costly','ghostly','wobbly','sly','ply','folly','gully','tally','rally','belly','dolly','molly','sally','billy','willy'}
rows=[]
for p in d:
    a=p['metadata']['author'];e=p['metadata']['era'];T=p['tokens']
    for i,t in enumerate(T):
        if t.get('p_newline',0)>=0.9: continue
        if not t['token'].startswith(' '): continue
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or len(w)<4: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue  # split word
        ly=w.endswith('ly') and w not in NOT and len(w)>=5
        rows.append((a,e,ly,t['s2'],t['surprisal'],t['entropy'],w,i/len(T)))
rng=np.random.default_rng(0)
def boot(sel):
    by=collections.defaultdict(list)
    for r in sel: by[r[0]].append(r[3])
    ks=list(by);m=np.array([np.mean(by[k]) for k in ks]);w=np.array([len(by[k]) for k in ks],float)
    bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(ks),len(ks));bs.append((m[i]*w[i]).sum()/w[i].sum())
    return [round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)]
L=[r for r in rows if r[2]];O=[r for r in rows if not r[2]]
res={'n_ly':len(L),'n_other':len(O)}
for nm,s in(('ly',L),('other',O)):
    res[nm]=dict(s2=round(np.mean([r[3] for r in s]),3),surp=round(np.mean([r[4] for r in s]),3),ent=round(np.mean([r[5] for r in s]),3),ci=boot(s))
# within-poet paired diff
by=collections.defaultdict(lambda:[[],[]])
for r in rows: by[r[0]][0 if r[2] else 1].append(r[3])
df=[];wt=[]
for a,(x,y) in by.items():
    if len(x)>=5 and len(y)>=20: df.append(np.mean(x)-np.mean(y));wt.append(len(x))
df=np.array(df);wt=np.array(wt,float)
res['within_poet']=dict(poets=len(df),diff=round(float((df*wt).sum()/wt.sum()),3),poets_pos=int((df>0).sum()))
bs=[]
for _ in range(2000):
    i=rng.integers(0,len(df),len(df));bs.append((df[i]*wt[i]).sum()/wt[i].sum())
res['within_poet']['ci']=[round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)]
# by era
er=collections.defaultdict(lambda:[[],[]])
for r in rows: er[r[1]][0 if r[2] else 1].append(r[3])
res['era']={k:dict(n=len(v[0]),ly=round(np.mean(v[0]),2),oth=round(np.mean(v[1]),2),diff=round(np.mean(v[0])-np.mean(v[1]),2)) for k,v in er.items() if len(v[0])>=30}
# top words
c=collections.defaultdict(list)
for r in L:c[r[6]].append(r[3])
res['top_ly']=sorted([(k,len(v),round(np.mean(v),2)) for k,v in c.items() if len(v)>=6],key=lambda x:-x[2])
# position: sentence-final ly (before punct) vs medial
res['pos_in_poem']={q:round(float(np.mean([r[3] for r in L if q<=r[7]<q+.25])),2) for q in(0,.25,.5,.75)}
json.dump(res,open('results/ly_adverb_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
# entropy-matched control (S2 = surp - ent, so matching on entropy isolates surprisal)
bins=[0,3,5,7,9,11,20]
m=[];
for lo,hi in zip(bins,bins[1:]):
    a=[r[3] for r in L if lo<=r[5]<hi];b=[r[3] for r in O if lo<=r[5]<hi]
    if len(a)>=5: m.append((lo,hi,len(a),round(np.mean(a),2),round(np.mean(b),2)))
res['entropy_matched']=m
w=np.array([x[2] for x in m],float);res['matched_diff']=round(float(sum((x[3]-x[4])*x[2] for x in m)/w.sum()),3)
# 'ly' words by rank of model's top1 = was suppressed an -ly?
json.dump(res,open('results/ly_adverb_s2.json','w'),indent=1);print(m,res['matched_diff'])
