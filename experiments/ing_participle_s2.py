"""-ing words (participles/gerunds) vs other words and vs -ed words: S2, entropy-matched, within-poet.
Heuristic: len>=6 ending -ing, excluding common non-verbal -ing nouns/function words. -ed: len>=5 ending -ed."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'during','morning','evening','nothing','something','anything','everything','spring','string','thing','things','king','sing','bring','wing','ring','sting','swing','darling','building','ceiling','feeling','feelings','beginning','meaning','morning','mourning','wedding','clothing','sibling','offspring','farthing','herring','lightning','sterling'}
rows=[]
for p in d:
    a=p['metadata']['author'];T=p['tokens']
    for i,t in enumerate(T):
        if t.get('p_newline',0)>=.9 or not t['token'].startswith(' '):continue
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or len(w)<5:continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']):continue
        if w.endswith('ing') and len(w)>=6 and w not in NOT:g='ing'
        elif w.endswith('ed') and len(w)>=5:g='ed'
        else:g='oth'
        rows.append((a,g,t['s2'],t['surprisal'],t['entropy'],w))
rng=np.random.default_rng(0)
def boot(sel):
    by=collections.defaultdict(list)
    for r in sel:by[r[0]].append(r[2])
    ks=list(by);m=np.array([np.mean(by[k]) for k in ks]);w=np.array([len(by[k]) for k in ks],float);bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(ks),len(ks));bs.append((m[i]*w[i]).sum()/w[i].sum())
    return [round(float(np.percentile(bs,2.5)),2),round(float(np.percentile(bs,97.5)),2)]
res={}
for g in('ing','ed','oth'):
    s=[r for r in rows if r[1]==g]
    res[g]=dict(n=len(s),s2=round(np.mean([r[2] for r in s]),2),surp=round(np.mean([r[3] for r in s]),2),ent=round(np.mean([r[4] for r in s]),2),ci=boot(s))
bins=[0,3,5,7,9,11,20]
def matched(g1,g2):
    out=[];num=den=0
    for lo,hi in zip(bins,bins[1:]):
        a=[r[2] for r in rows if r[1]==g1 and lo<=r[4]<hi];b=[r[2] for r in rows if r[1]==g2 and lo<=r[4]<hi]
        if len(a)>=5 and len(b)>=5:out.append((lo,hi,len(a),len(b),round(np.mean(a),2),round(np.mean(b),2)));num+=(np.mean(a)-np.mean(b))*len(a);den+=len(a)
    return out,round(num/den,2)
res['ing_vs_oth']=matched('ing','oth');res['ed_vs_oth']=matched('ed','oth');res['ing_vs_ed']=matched('ing','ed')
by=collections.defaultdict(lambda:{'ing':[],'oth':[]})
for r in rows:
    if r[1] in('ing','oth'):by[r[0]][r[1]].append(r[2])
df=[(np.mean(v['ing'])-np.mean(v['oth']),len(v['ing'])) for v in by.values() if len(v['ing'])>=10]
res['within_poet_ing_minus_oth']=dict(poets=len(df),diff=round(sum(x*w for x,w in df)/sum(w for _,w in df),2),pos=sum(x>0 for x,_ in df))
c=collections.defaultdict(list)
for r in rows:
    if r[1]=='ing':c[r[5]].append(r[2])
res['top_ing']=sorted([(k,len(v),round(float(np.mean(v)),1)) for k,v in c.items() if len(v)>=8],key=lambda x:-x[2])[:8]
res['bottom_ing']=sorted([(k,len(v),round(float(np.mean(v)),1)) for k,v in c.items() if len(v)>=8],key=lambda x:x[2])[:8]
json.dump(res,open('results/ing_participle_s2.json','w'),indent=1,default=float);print(json.dumps(res,default=float,indent=0))
