"""
Subword continuation vs word-initial tokens.
Question: when a poet uses a word GPT-2 must split into several BPE pieces, where does the
surprise live? Compare S2 on the first piece (word-initial, leading space) vs continuation
pieces (no leading space, alphabetic). Continuation pieces are a natural control: once the
first piece is chosen, the rest is largely determined by spelling, so S2 there should be
~ -entropy-limited. Then ask: is first-piece S2 of multi-piece words higher than of
single-piece words (rare-word tax), and do eras/poets differ?
"""
import json, re, statistics as st, collections, random
d = json.load(open('results/corpus_results.json'))
d = [p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
def alpha(t): return re.sub(r'[^A-Za-z]','',t)
single, first, cont = [], [], []
per_poem = []
by_era = collections.defaultdict(lambda: {'single':[], 'first':[], 'cont':[]})
cont_surp=[]; first_surp=[]; single_surp=[]
for p in d:
    T = p['tokens']; n=len(T); ps=[0,0,0]
    for i,t in enumerate(T):
        tok=t['token']
        if not alpha(tok) or '\n' in tok: continue
        word_start = tok.startswith(' ') or i==0 or ('\n' in T[i-1]['token'])
        nxt_cont = i+1<n and alpha(T[i+1]['token']) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"^[A-Za-z]",T[i+1]['token'])
        e=by_era[p['metadata']['era']]
        if word_start and not nxt_cont:
            single.append(t['s2']); single_surp.append(t['surprisal']); e['single'].append(t['s2']); ps[0]+=1
        elif word_start and nxt_cont:
            first.append(t['s2']); first_surp.append(t['surprisal']); e['first'].append(t['s2']); ps[1]+=1
        elif re.match(r"^[A-Za-z]",tok):
            cont.append(t['s2']); cont_surp.append(t['surprisal']); e['cont'].append(t['s2']); ps[2]+=1
    per_poem.append(ps)
m=lambda x: round(st.mean(x),3) if x else None
res={'n':{'single':len(single),'first':len(first),'cont':len(cont)},
 'mean_s2':{'single':m(single),'first':m(first),'cont':m(cont)},
 'mean_surprisal':{'single':m(single_surp),'first':m(first_surp),'cont':m(cont_surp)},
 'frac_cont_negative_s2':round(sum(x<0 for x in cont)/len(cont),3),
 'frac_single_negative_s2':round(sum(x<0 for x in single)/len(single),3),
 'frac_first_negative_s2':round(sum(x<0 for x in first)/len(first),3),
 'frac_multi_pieces_all_words':round(len(first)/(len(first)+len(single)),4)}
# bootstrap diff first vs single
random.seed(0)
def boot(a,b,k=1000):
    ds=[]
    for _ in range(k):
        ds.append(st.mean(random.choices(a,k=2000))-st.mean(random.choices(b,k=2000)))
    ds.sort(); return [round(ds[25],3),round(ds[975],3)]
res['boot_first_minus_single_95ci']=boot(first,single)
res['boot_cont_minus_single_95ci']=boot(cont,single)
res['era']={k:{a:(m(v[a]),len(v[a])) for a in v} for k,v in sorted(by_era.items())}
# poems with highest multi-piece fraction
rows=[]
for p,ps in zip(d,per_poem):
    w=ps[0]+ps[1]
    if w>=40: rows.append((ps[1]/w,p['metadata']['author'],p['metadata']['title']))
rows.sort(reverse=True)
res['top_multipiece_poems']=[(round(a,3),b,c) for a,b,c in rows[:8]]
res['bottom_multipiece_poems']=[(round(a,3),b,c) for a,b,c in rows[-5:]]
# correlation of poem multipiece frac with poem mean s2
import numpy as np
fr=[];ms=[]
for p,ps in zip(d,per_poem):
    w=ps[0]+ps[1]
    if w>=40:
        fr.append(ps[1]/w); ms.append(st.mean(t['s2'] for t in p['tokens']))
res['corr_multipiece_frac_vs_poem_mean_s2']=round(float(np.corrcoef(fr,ms)[0,1]),3)
json.dump(res,open('results/subword_continuation_s2.json','w'),indent=1)
print(json.dumps(res,indent=1))
