"""-ing forms split by syntactic frame: progressive (after be-aux), adjunct (after comma/line start), prenominal/other (after det/prep etc).
Follow-up to ing_participle_s2. Heuristic, no POS tagger."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
NOT={'during','morning','evening','nothing','something','anything','everything','spring','string','thing','things','king','sing','bring','wing','ring','sting','swing','darling','building','ceiling','feeling','feelings','beginning','meaning','mourning','wedding','clothing','sibling','offspring','farthing','herring','lightning','sterling'}
BE={'am','is','are','was','were','be','been','being',"'m","'s","'re",'am','keep','kept','stand','stood','sat','lay','came','go','went'}
BE={'am','is','are','was','were','be','been'}
DET={'the','a','an','this','that','these','those','my','his','her','their','our','your','its','no','some','every','with','of','in','on','by','for','to','from','through','at'}
rows=[]
for p in d:
    a=p['metadata']['author'];T=p['tokens']
    for i,t in enumerate(T):
        if i<1 or t.get('p_newline',0)>=.9 or not t['token'].startswith(' '):continue
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or len(w)<5:continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']):continue
        prev=T[i-1]['token'];pw=prev.strip().lower()
        isi=w.endswith('ing') and len(w)>=6 and w not in NOT
        if not isi:
            g='oth'
        elif pw in BE: g='progressive'
        elif pw in DET: g='after_det_prep'
        elif re.fullmatch(r'[,;:.\-—!?]+',pw) or '\n' in prev: g='adjunct'
        else: g='ing_other'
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
for g in('progressive','adjunct','after_det_prep','ing_other','oth'):
    s=[r for r in rows if r[1]==g]
    res[g]=dict(n=len(s),s2=round(float(np.mean([r[2] for r in s])),2),surp=round(float(np.mean([r[3] for r in s])),2),ent=round(float(np.mean([r[4] for r in s])),2),ci=boot(s))
bins=[0,3,5,7,9,11,20]
def matched(g1,g2):
    num=den=0
    for lo,hi in zip(bins,bins[1:]):
        a=[r[2] for r in rows if r[1]==g1 and lo<=r[4]<hi];b=[r[2] for r in rows if r[1]==g2 and lo<=r[4]<hi]
        if len(a)>=5 and len(b)>=5:num+=(np.mean(a)-np.mean(b))*len(a);den+=len(a)
    return round(float(num/den),2) if den else None
for g in('progressive','adjunct','after_det_prep','ing_other'):res[g]['matched_vs_oth']=matched(g,'oth')
by=collections.defaultdict(lambda:collections.defaultdict(list))
for r in rows:by[r[0]][r[1]].append(r[2])
for g in('progressive','adjunct','after_det_prep'):
    df=[(np.mean(v[g])-np.mean(v['oth']),len(v[g])) for v in by.values() if len(v[g])>=5]
    res[g]['within_poet']=dict(poets=len(df),diff=round(float(sum(x*w for x,w in df)/sum(w for _,w in df)),2) if df else None,pos=int(sum(x>0 for x,_ in df)))
json.dump(res,open('results/ing_progressive_vs_adjunct.json','w'),indent=1);print(json.dumps(res,indent=0))
