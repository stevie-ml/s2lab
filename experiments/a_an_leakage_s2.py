"""a/an phonological leakage: choosing 'an' commits to a vowel-initial next word, so it should collapse next-token entropy.
Compare entropy/S2 of the word after 'an' vs 'a' vs 'the', and S2 of the article itself; poet-level bootstrap."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
rows=[]
for p in d:
    a=p['metadata']['author']; T=p['tokens']
    for i,t in enumerate(T[:-1]):
        w=t['token'].strip().lower()
        if w in('a','an','the') and t['token'].startswith(' ') or (i==0 and w in('a','an','the')):
            n=T[i+1]
            if n['token'].startswith(' ') and re.fullmatch(r"[A-Za-z]+",n['token'].strip()):
                rows.append((a,w,t['s2'],t['surprisal'],t['entropy'],n['s2'],n['surprisal'],n['entropy'],n['token'].strip().lower()[0] in 'aeiou'))
res={'n':len(rows)}
rng=np.random.default_rng(0)
def pb(vals,auth):
    by=collections.defaultdict(list)
    for v,a in zip(vals,auth): by[a].append(v)
    ks=list(by); m=np.array([np.mean(by[k]) for k in ks]); w=np.array([len(by[k]) for k in ks],float)
    bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(ks),len(ks)); bs.append((m[i]*w[i]).sum()/w[i].sum())
    return [round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)]
for w in('a','an','the'):
    r=[x for x in rows if x[1]==w]
    res[w]=dict(n=len(r),art_s2=round(np.mean([x[2] for x in r]),3),art_surprisal=round(np.mean([x[3] for x in r]),3),
      next_entropy=round(np.mean([x[7] for x in r]),3),next_surprisal=round(np.mean([x[6] for x in r]),3),next_s2=round(np.mean([x[5] for x in r]),3),
      next_s2_ci=pb([x[5] for x in r],[x[0] for x in r]),vowel_next=round(np.mean([x[8] for x in r]),3))
# 'a' followed by vowel-initial (mismatch/archaic) vs consonant
for w in('a','an'):
    for v in(True,False):
        r=[x for x in rows if x[1]==w and x[8]==v]
        if r: res[f'{w}_{"vowel" if v else "cons"}_next']=dict(n=len(r),next_s2=round(np.mean([x[5] for x in r]),3),next_ent=round(np.mean([x[7] for x in r]),3),next_surp=round(np.mean([x[6] for x in r]),3))
# paired within-poet: an vs a, next S2
by=collections.defaultdict(lambda:collections.defaultdict(list))
for x in rows: by[x[0]][x[1]].append(x)
dif=[];dent=[];wt=[]
for a,g in by.items():
    if len(g['an'])>=3 and len(g['a'])>=5:
        dif.append(np.mean([x[5] for x in g['an']])-np.mean([x[5] for x in g['a']]))
        dent.append(np.mean([x[7] for x in g['an']])-np.mean([x[7] for x in g['a']])); wt.append(len(g['an']))
wt=np.array(wt,float)
res['within_poet']=dict(poets=len(dif),an_minus_a_next_s2=round(float((np.array(dif)*wt).sum()/wt.sum()),3),an_minus_a_next_entropy=round(float((np.array(dent)*wt).sum()/wt.sum()),3),poets_an_lower_entropy=int((np.array(dent)<0).sum()))
# top 'an' continuations
c=collections.Counter(x[8] and 'x' or 'y' for x in rows)
an=collections.Counter(x[-1] for x in rows if x[1]=='an')
res['top_surprising_an_nexts']=sorted([(x[8],) for x in []])
json.dump(res,open('results/a_an_leakage_s2.json','w'),indent=1,default=str);print(json.dumps(res,indent=1,default=str))
