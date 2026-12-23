"""Control for destruction-verb S2 premium: per-word, per-poet within-poet diff, bootstrap by poet,
leave-one-word-out, and intransitive (next token is punctuation/newline) vs transitive."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
DES=set("kill killed kills break breaks broke broken burn burned burns burnt die dies died dying destroy destroyed tear tore torn crush crushed bury buried drown drowned".split())
rows=[]
for p in d:
    a=p['metadata']['author'];T=p['tokens']
    for i,t in enumerate(T):
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or not t['token'].startswith(' '): continue
        if i+1<len(T) and re.fullmatch(r"[a-z]+",T[i+1]['token']): continue
        nx=T[i+1]['token'] if i+1<len(T) else '\n'
        intr = not nx.startswith(' ') or nx.strip()=='' 
        rows.append((a,w,t['s2'],intr))
m=lambda x:round(float(np.mean(x)),3)
res={'n':len(rows),'base':m([r[2] for r in rows])}
dr=[r for r in rows if r[1] in DES]
res['des_n']=len(dr);res['des_s2']=m([r[2] for r in dr])
pw=collections.defaultdict(list)
for r in dr: pw[r[1]].append(r[2])
res['per_word']={w:[len(v),m(v)] for w,v in sorted(pw.items(),key=lambda x:-len(x[1]))}
# leave-one-word-out
res['loo']={w:m([r[2] for r in dr if r[1]!=w]) for w in list(res['per_word'])[:6]}
# die-family vs rest
die={'die','dies','died','dying'}
res['die_family']=[len([r for r in dr if r[1] in die]),m([r[2] for r in dr if r[1] in die])]
res['non_die']=[len([r for r in dr if r[1] not in die]),m([r[2] for r in dr if r[1] not in die])]
# word-matched: compare to other content-ish words with similar freq? use all non-DES words baseline
# within-poet diff
auth=collections.defaultdict(list)
for r in rows: auth[r[0]].append(r)
diffs=[];ws=[]
for a,rs in auth.items():
    x=[r[2] for r in rs if r[1] in DES]; o=[r[2] for r in rs if r[1] not in DES]
    if len(x)>=3 and len(o)>=30: diffs.append(np.mean(x)-np.mean(o)); ws.append(len(x))
diffs=np.array(diffs);ws=np.array(ws,float)
rng=np.random.default_rng(0);bs=[]
for _ in range(3000):
    ix=rng.integers(0,len(diffs),len(diffs)); bs.append((diffs[ix]*ws[ix]).sum()/ws[ix].sum())
res['within_poet']=dict(poets=len(diffs),diff=round(float((diffs*ws).sum()/ws.sum()),3),ci=[round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)],pos=f'{int((diffs>0).sum())}/{len(diffs)}')
res['transitivity']={k:[len(v),m(v)] for k,v in {'intransitive_end':[r[2] for r in dr if r[3]],'followed_by_word':[r[2] for r in dr if not r[3]]}.items()}
res['non_des_by_trans']={k:m([r[2] for r in rows if r[1] not in DES and r[3]==k]) for k in (True,False)}
res['authors_top']=collections.Counter(r[0] for r in dr).most_common(6)
json.dump(res,open('results/destruction_verb_control.json','w'),indent=1);print(json.dumps(res,indent=1))
