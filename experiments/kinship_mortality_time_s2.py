"""Kinship, mortality and time-passage lexicons vs S2 (word-level, p_newline<0.9, alpha tokens).
Reports S2, slot entropy, surprisal, next-word S2, bootstrap CI vs baseline, plus frequency-matched control
(baseline words with similar corpus frequency) to guard against a pure-frequency explanation."""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
L={'kinship':{'mother','father','mothers','fathers','son','sons','daughter','child','children','brother','brothers','sister','sisters','wife','husband','mama','mum','baby','family','parents','grandmother','grandfather'},
'mortality':{'death','die','died','dying','dead','grave','tomb','buried','bury','corpse','dust','ghost','ghosts','mortal','perish','coffin','funeral','bones','bone','kill','killed'},
'time':{'time','years','year','hours','hour','moment','moments','forever','ever','never','always','age','ages','past','future','yesterday','tomorrow','once','still','long','soon','now','then'}}
inv={w:c for c,s in L.items() for w in s}
A=re.compile(r" [A-Za-z]+")
g=collections.defaultdict(lambda:{'s2':[],'ent':[],'sur':[],'nx':[]}); base=[]; allw=collections.defaultdict(list)
for p in d:
    T=p['tokens']
    for i,t in enumerate(T):
        if not A.fullmatch(t['token']) or t.get('p_newline',0)>=0.9: continue
        w=t['token'].strip().lower(); base.append(t['s2']); allw[w].append(t['s2'])
        c=inv.get(w)
        if c:
            v=g[c]; v['s2'].append(t['s2']); v['ent'].append(t['entropy']); v['sur'].append(t['surprisal'])
            if i+1<len(T) and A.fullmatch(T[i+1]['token']): v['nx'].append(T[i+1]['s2'])
m=lambda x:round(float(np.mean(x)),3)
random.seed(0)
def ci(a,b):
    bs=sorted(np.mean(random.choices(a,k=len(a)))-np.mean(random.choices(b,k=len(b))) for _ in range(1000));return [round(float(np.mean(a)-np.mean(b)),3),round(bs[25],3),round(bs[975],3)]
res={'baseline':{'n':len(base),'s2':m(base)}}
# frequency-matched control: non-lexicon words with count within +-30% of each lexicon word's count
for c,s in L.items():
    v=g[c]; ctrl=[]
    for w in s:
        n=len(allw.get(w,[]))
        if n<5: continue
        cand=[x for x,y in allw.items() if x not in inv and 0.7*n<=len(y)<=1.3*n]
        for x in cand: ctrl+= allw[x]
    res[c]={'n':len(v['s2']),'s2':m(v['s2']),'ent':m(v['ent']),'sur':m(v['sur']),'next_s2':m(v['nx']),'diff_vs_base':ci(v['s2'],base),'freq_matched_ctrl_n':len(ctrl),'freq_matched_s2':m(ctrl),'diff_vs_freq_matched':ci(v['s2'],ctrl) if ctrl else None}
perw={w:allw[w] for w in inv if len(allw.get(w,[]))>=15}
res['per_word']={w:[len(v),m(v),inv[w]] for w,v in sorted(perw.items(),key=lambda x:m(x[1]))}
# era split
era=collections.defaultdict(lambda:collections.defaultdict(list))
for p in d:
    e=p['metadata']['era']
    for t in p['tokens']:
        w=t['token'].strip().lower()
        if A.fullmatch(t['token']) and w in inv and t.get('p_newline',0)<0.9: era[inv[w]][e].append(t['s2'])
res['by_era']={c:{e:[len(v),m(v)] for e,v in x.items() if len(v)>=25} for c,x in era.items()}
json.dump(res,open('results/kinship_mortality_time_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
