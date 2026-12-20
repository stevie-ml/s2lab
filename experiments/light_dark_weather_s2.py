"""Light/dark/weather lexicons vs S2 (word-level, newline-filtered: p_newline<0.9, no newline tokens).
Compares S2 of lexicon words, entropy of slot, and S2 of word following; bootstrap CI vs all-alpha baseline."""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
L={'light':{'light','sun','sunlight','shine','shining','shone','bright','gold','golden','glow','dawn','moon','star','stars','lamp','flame','fire','day'},
'dark':{'dark','darkness','night','shadow','shadows','shade','black','dusk','gloom','midnight','evening','blind'},
'weather':{'rain','snow','wind','storm','cloud','clouds','fog','mist','thunder','frost','ice','winter','summer','spring','autumn'}}
inv={w:c for c,s in L.items() for w in s}
A=re.compile(r" [A-Za-z]+")
g=collections.defaultdict(lambda:{'s2':[],'ent':[],'nx':[]}); base=[]
for p in d:
    T=p['tokens']
    for i,t in enumerate(T):
        if not A.fullmatch(t['token']) or t.get('p_newline',0)>=0.9: continue
        base.append(t['s2']); w=t['token'].strip().lower(); c=inv.get(w)
        if c:
            g[c]['s2'].append(t['s2']); g[c]['ent'].append(t['entropy'])
            if i+1<len(T) and A.fullmatch(T[i+1]['token']): g[c]['nx'].append(T[i+1]['s2'])
m=lambda x:round(float(np.mean(x)),3)
random.seed(0)
def ci(a,b):
    bs=sorted(np.mean(random.choices(a,k=len(a)))-np.mean(random.choices(b,k=len(b))) for _ in range(1000));return [round(float(np.mean(a)-np.mean(b)),3),round(bs[25],3),round(bs[975],3)]
res={'baseline':{'n':len(base),'s2':m(base)}}
for c in L:
    v=g[c]; res[c]={'n':len(v['s2']),'s2':m(v['s2']),'ent':m(v['ent']),'next_s2':m(v['nx']),'diff_vs_base':ci(v['s2'],base)}
perw=collections.defaultdict(list)
for p in d:
    for t in p['tokens']:
        w=t['token'].strip().lower()
        if A.fullmatch(t['token']) and w in inv and t.get('p_newline',0)<0.9: perw[w].append(t['s2'])
res['per_word']={w:[len(v),m(v)] for w,v in sorted(perw.items(),key=lambda x:-len(x[1])) if len(v)>=15}
json.dump(res,open('results/light_dark_weather_s2.json','w'),indent=1);print(json.dumps(res,indent=1))
