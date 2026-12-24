"""-ed words: preterite/finite vs passive/perfect participle (after be/have aux) vs other content words.
Same filters as ly_adverb_s2: p_newline<0.9, no control era, len>=4, entropy-matched + within-poet."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'need','indeed','speed','seed','weed','breed','bleed','feed','hundred','kindred','naked','wicked','sacred','wretched','beloved','red','bed','shed','sled','hatred','sacred','bed','greed','steed','creed','reed','deed','proceed','succeed','exceed','agreed'}
AUX={'was','were','been','be','is','are','am','being','had','has','have','having','get','got'}
rows=[]
for p in d:
    a=p['metadata']['author'];e=p['metadata']['era'];T=p['tokens']
    prev=None
    for i,t in enumerate(T):
        if not t['token'].startswith(' '):
            continue
        w=t['token'].strip().lower()
        pw=prev; 
        if re.fullmatch(r"[a-z]+",w): prev=w
        else: prev=None
        if t.get('p_newline',0)>=0.9: continue
        if not re.fullmatch(r"[a-z]+",w) or len(w)<4: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue
        ed=w.endswith('ed') and w not in NOT and len(w)>=5
        cls='other'
        if ed: cls='part' if pw in AUX else 'pret'
        rows.append((a,e,cls,t['s2'],t['surprisal'],t['entropy'],w))
rng=np.random.default_rng(0)
def boot(sel):
    by=collections.defaultdict(list)
    for r in sel: by[r[0]].append(r[3])
    ks=list(by);m=np.array([np.mean(by[k]) for k in ks]);w=np.array([len(by[k]) for k in ks],float)
    bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(ks),len(ks));bs.append((m[i]*w[i]).sum()/w[i].sum())
    return [round(float(np.percentile(bs,2.5)),2),round(float(np.percentile(bs,97.5)),2)]
res={}
O=[r for r in rows if r[2]=='other']
for c in('part','pret','other'):
    s=[r for r in rows if r[2]==c]
    res[c]=dict(n=len(s),s2=round(np.mean([r[3] for r in s]),2),surp=round(np.mean([r[4] for r in s]),2),ent=round(np.mean([r[5] for r in s]),2),ci=boot(s))
bins=[0,3,5,7,9,11,20]
for c in('part','pret'):
    L=[r for r in rows if r[2]==c];m=[]
    for lo,hi in zip(bins,bins[1:]):
        a=[r[3] for r in L if lo<=r[5]<hi];b=[r[3] for r in O if lo<=r[5]<hi]
        if len(a)>=5:m.append((len(a),np.mean(a)-np.mean(b)))
    res[c]['matched_diff']=round(sum(x*n for n,x in m)/sum(n for n,_ in m),2)
    by=collections.defaultdict(lambda:[[],[]])
    for r in rows:
        if r[2]==c: by[r[0]][0].append(r[3])
        elif r[2]=='other': by[r[0]][1].append(r[3])
    df=[(np.mean(x)-np.mean(y),len(x)) for x,y in by.values() if len(x)>=5 and len(y)>=20]
    res[c]['within_poet']=dict(poets=len(df),pos=sum(1 for x,_ in df if x>0),diff=round(sum(x*n for x,n in df)/sum(n for _,n in df),2))
cc=collections.defaultdict(list)
for r in rows:
    if r[2]!='other': cc[r[6]].append(r[3])
res['top']=sorted([(k,len(v),round(np.mean(v),2)) for k,v in cc.items() if len(v)>=8],key=lambda x:-x[2])
json.dump(res,open('results/ed_participle_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
