"""Irregular preterites (went, saw, stood...) vs regular -ed preterites vs baseline. Tests whether the preterite premium is morphological or frame-licensing."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'need','indeed','speed','seed','weed','breed','bleed','feed','hundred','kindred','naked','wicked','sacred','wretched','beloved','red','bed','shed','sled','hatred','greed','steed','creed','reed','deed','proceed','succeed','exceed','agreed'}
AUX={'was','were','been','be','is','are','am','being','had','has','have','having','get','got'}
IRR=set('went saw came took gave made said knew thought found told stood felt kept held heard ran fell sat spoke wrote rose grew drew lay broke woke sang swung flew threw wore bore began brought caught taught sought bought slept wept swept crept met led fled sent spent lent built lost shook strode sprang rang sank swam stole chose froze rode drove hung stung struck sold paid laid whispered'.split())-{'whispered'}
rows=[];prev=None
for p in d:
    a=p['metadata']['author'];T=p['tokens'];prev=None
    for i,t in enumerate(T):
        if not t['token'].startswith(' '): continue
        w=t['token'].strip().lower();pw=prev
        prev=w if re.fullmatch(r"[a-z]+",w) else None
        if t.get('p_newline',0)>=0.9 or not re.fullmatch(r"[a-z]+",w) or len(w)<4: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue
        if w in IRR: cls='irr_part' if pw in AUX else 'irr'
        elif w.endswith('ed') and w not in NOT and len(w)>=5: cls='part' if pw in AUX else 'reg'
        else: cls='other'
        rows.append((a,cls,t['s2'],t['surprisal'],t['entropy'],w))
rng=np.random.default_rng(0)
def boot(sel):
    by=collections.defaultdict(list)
    for r in sel: by[r[0]].append(r[2])
    ks=list(by);m=np.array([np.mean(by[k]) for k in ks]);w=np.array([len(by[k]) for k in ks],float);bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(ks),len(ks));bs.append((m[i]*w[i]).sum()/w[i].sum())
    return [round(float(np.percentile(bs,2.5)),2),round(float(np.percentile(bs,97.5)),2)]
res={};O=[r for r in rows if r[1]=='other']
for c in('irr','irr_part','reg','part','other'):
    s=[r for r in rows if r[1]==c]
    res[c]=dict(n=len(s),s2=round(np.mean([r[2] for r in s]),2),surp=round(np.mean([r[3] for r in s]),2),ent=round(np.mean([r[4] for r in s]),2),ci=boot(s))
bins=[0,3,5,7,9,11,20]
for c in('irr','irr_part','reg'):
    L=[r for r in rows if r[1]==c];m=[]
    for lo,hi in zip(bins,bins[1:]):
        a=[r[2] for r in L if lo<=r[4]<hi];b=[r[2] for r in O if lo<=r[4]<hi]
        if len(a)>=5:m.append((len(a),np.mean(a)-np.mean(b)))
    res[c]['matched_diff']=round(sum(x*n for n,x in m)/sum(n for n,_ in m),2)
    by=collections.defaultdict(lambda:[[],[]])
    for r in rows:
        if r[1]==c: by[r[0]][0].append(r[2])
        elif r[1]=='other': by[r[0]][1].append(r[2])
    df=[(np.mean(x)-np.mean(y),len(x)) for x,y in by.values() if len(x)>=5 and len(y)>=20]
    res[c]['within_poet']=dict(poets=len(df),pos=sum(1 for x,_ in df if x>0),diff=round(sum(x*n for x,n in df)/max(1,sum(n for _,n in df)),2))
cc=collections.defaultdict(list)
for r in rows:
    if r[1]=='irr': cc[r[5]].append(r[2])
res['top']=sorted([(k,len(v),round(np.mean(v),2)) for k,v in cc.items() if len(v)>=8],key=lambda x:-x[2])
json.dump(res,open('results/irregular_preterite_s2.json','w'),indent=1);print(json.dumps(res))
