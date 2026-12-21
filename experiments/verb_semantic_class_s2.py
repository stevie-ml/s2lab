"""Verb semantic classes (motion, perception, speech, cognition, emotion, creation/destruction, stative) vs S2.
Hypothesis: stative/cognition verbs are predictable function-like slots (low S2); motion/destruction verbs carry more choice."""
import json, re, numpy as np, collections
from scipy import stats
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
V={
'motion':"go goes going went gone come comes coming came run runs running ran walk walks walking walked fly flies flying flew fall falls falling fell rise rises rising rose climb climbs climbed leap leaps leapt sail sails sailed drift drifts drifted wander wandered pass passed passes".split(),
'perception':"see sees seeing saw seen look looks looking looked hear hears heard hearing watch watched watches behold beheld listen listened feel feels felt smell smelled".split(),
'speech':"say says said saying speak speaks spoke speaking tell tells told call called calls cry cried cries whisper whispered sing sings sang sung ask asked answer answered shout shouted".split(),
'cognition':"think thinks thought know knows knew known remember remembered remembers forget forgot forgotten believe believed dream dreamed dreams imagine imagined understand understood wonder wondered".split(),
'emotion':"love loves loved loving hate hated fear feared grieve grieved mourn mourned weep wept weeps laugh laughed smile smiled hope hoped long longed desire desired".split(),
'destruction':"kill killed kills break breaks broke broken burn burned burns burnt die dies died dying destroy destroyed tear tore torn crush crushed bury buried drown drowned".split(),
'creation':"make makes made build built builds create created write wrote written sow sowed plant planted bear bore born weave wove carve carved".split(),
'stative':"be is are was were been am being have has had having seem seems seemed remain remained stand stands stood lie lies lay sit sat exist".split(),
}
w2c={}
for c,ws in V.items():
    for w in ws: w2c.setdefault(w,[]).append(c)
w2c={w:c[0] for w,c in w2c.items() if len(c)==1}
by=collections.defaultdict(list); allc=[]; nxt=collections.defaultdict(list); era=collections.defaultdict(lambda:collections.defaultdict(list)); bw=collections.defaultdict(list)
for p in d:
    T=p['tokens']; e=p['metadata']['era']
    for i,t in enumerate(T):
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w) or not t['token'].startswith(' '): continue
        if i+1<len(T) and re.fullmatch(r"[a-z]+",T[i+1]['token']): continue
        allc.append(t['s2'])
        if w in w2c:
            c=w2c[w]; by[c].append((t['s2'],t['surprisal'],t['entropy'])); era[c][e].append(t['s2']); bw[w].append(t['s2'])
            if i+1<len(T): nxt[c].append(T[i+1]['s2'])
base=np.array(allc); m=lambda x:round(float(np.mean(x)),3)
res={'n_all':len(allc),'base_s2':m(base),'classes':{}}
for c,rs in by.items():
    a=np.array(rs); pv=stats.mannwhitneyu(a[:,0],base)[1]
    res['classes'][c]=dict(n=len(a),s2=m(a[:,0]),sur=m(a[:,1]),ent=m(a[:,2]),next_s2=m(nxt[c]),pct_gt4=m(a[:,0]>4),p=float(f'{pv:.2g}'))
res['by_era']={c:{e:[len(v),m(v)] for e,v in ev.items() if len(v)>=25} for c,ev in era.items()}
res['top_words']={w:[len(v),m(v)] for w,v in sorted(bw.items(),key=lambda x:-len(x[1]))[:40]}
json.dump(res,open('results/verb_semantic_class_s2.json','w'),indent=1)
print(json.dumps({k:res[k] for k in ['n_all','base_s2','classes']},indent=1)); print(json.dumps(res['by_era'])[:1800])
