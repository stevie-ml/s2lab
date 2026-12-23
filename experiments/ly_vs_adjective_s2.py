"""-ly adverbs vs adjectives (both optional modifiers). Adjectives = suffix set (-ous,-ful,-less,-ive,-ic,-ish,-ent/-ant excluded) + hand list of common adjectives.
Same filters as ly_adverb_s2.py. Entropy-matched diffs + poet bootstrap."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'only','family','early','lonely','lovely','holy','july','italy','belly','jelly','silly','ugly','rely','reply','supply','apply','ally','bully','curly','friendly','lively','deadly','daily','likely','lowly','kindly','heavenly','earthly','worldly','manly','womanly','orderly','elderly','timely','costly','ghostly','wobbly','folly','gully','tally','rally'}
ADJ=set("dark light long old young small great little white black red green blue golden bright cold warm sweet soft hard deep high low loud quiet still dead alive free strange new good bad wild gentle silent empty full pale grey gray heavy slow sharp thin wide broken lost last first dear fair proud sad happy lonely cruel bitter naked mortal eternal holy human".split())
SUF=('ous','ful','less','ive','ic','ish','ible','able')
rows=[]
for p in d:
    a=p['metadata']['author'];T=p['tokens']
    for i,t in enumerate(T):
        if t.get('p_newline',0)>=.9 or not t['token'].startswith(' '):continue
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or len(w)<4:continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']):continue
        if w.endswith('ly') and w not in NOT and len(w)>=5:g='ly'
        elif w in ADJ or (w.endswith(SUF) and len(w)>=6):g='adj'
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
for g in('ly','adj','oth'):
    s=[r for r in rows if r[1]==g]
    res[g]=dict(n=len(s),s2=round(np.mean([r[2] for r in s]),2),surp=round(np.mean([r[3] for r in s]),2),ent=round(np.mean([r[4] for r in s]),2),ci=boot(s))
bins=[0,3,5,7,9,11,20]
def matched(g1,g2):
    out=[];num=den=0
    for lo,hi in zip(bins,bins[1:]):
        a=[r[2] for r in rows if r[1]==g1 and lo<=r[4]<hi];b=[r[2] for r in rows if r[1]==g2 and lo<=r[4]<hi]
        if len(a)>=5 and len(b)>=5:out.append((lo,hi,len(a),len(b),round(np.mean(a),2),round(np.mean(b),2)));num+=(np.mean(a)-np.mean(b))*len(a);den+=len(a)
    return out,round(num/den,2)
res['ly_vs_adj']=matched('ly','adj');res['adj_vs_oth']=matched('adj','oth');res['ly_vs_oth']=matched('ly','oth')
# within-poet ly - adj
by=collections.defaultdict(lambda:{'ly':[],'adj':[]})
for r in rows:
    if r[1] in('ly','adj'):by[r[0]][r[1]].append(r[2])
df=[(np.mean(v['ly'])-np.mean(v['adj']),len(v['ly'])) for v in by.values() if len(v['ly'])>=5 and len(v['adj'])>=20]
res['within_poet_ly_minus_adj']=dict(poets=len(df),diff=round(sum(x*w for x,w in df)/sum(w for _,w in df),2),pos=sum(x>0 for x,_ in df))
json.dump(res,open('results/ly_vs_adjective_s2.json','w'),indent=1,default=float);print(json.dumps(res,default=float))
