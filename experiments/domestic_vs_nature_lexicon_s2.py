"""Domestic/food/urban/industrial vs pastoral lexicons: S2 signatures of concrete-noun domains.
Hypothesis: domains the model rarely associates with 'poetic' contexts (food, household, urban-industrial)
yield higher S2 than pastoral (flower/tree/water/sky) words, which are conventional poetic furniture."""
import json, re, numpy as np, collections
from scipy import stats
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
V={
'food_drink':"bread wine milk honey salt sugar butter meat fish apple apples plum plums cheese tea coffee soup egg eggs cake pie beer cup supper dinner breakfast kitchen oil wheat corn grain cherry cherries peach peaches".split(),
'household':"table chair door window floor wall roof room bed house kitchen lamp candle clock mirror shelf stove pot pan plate glass knife spoon broom curtain curtains blanket stairs hall porch".split(),
'urban_industrial':"city street streets factory machine machines train trains wire wires car cars bridge tower office subway taxi engine engines iron steel smoke pavement traffic crowd crowds shop shops market".split(),
'pastoral':"flower flowers rose roses tree trees grass meadow meadows field fields hill hills valley brook stream river woods forest leaf leaves bloom blossom blossoms lily daisy violet violets green garden".split(),
'sky_celestial':"sky skies star stars moon sun cloud clouds heaven heavens sunset dawn twilight evening morning".split(),
'sea_water':"sea seas ocean wave waves tide shore water waters rain fountain river lake ship ships sail sails".split(),
'body':"hand hands eye eyes face mouth lips hair heart arm arms foot feet head finger fingers breast skin bone bones blood".split(),
}
w2c={w:c for c,ws in V.items() for w in ws if not (w in sum([V[k] for k in V if k!=c],[]))}
by=collections.defaultdict(list); allc=[]
for p in d:
    toks=p['tokens']
    for i,t in enumerate(toks):
        w=t['token'].strip().lower()
        if not re.fullmatch(r"[a-z]+",w): continue
        # whole-word only: next token must not be a subword continuation
        if i+1<len(toks) and re.fullmatch(r"[a-z]+",toks[i+1]['token']): continue
        rec=(t['s2'],t['surprisal'],t['entropy'],p['metadata']['era'],p['metadata']['author'],w)
        if w in w2c and t['token'].startswith(' '): by[w2c[w]].append(rec)
        allc.append(rec)
base=np.array([r[0] for r in allc]); 
res={'n_all':len(allc),'base_s2':round(float(base.mean()),3),'base_sur':round(float(np.mean([r[1] for r in allc])),3)}
res['domains']={}
for c,rs in by.items():
    s=np.array([r[0] for r in rs]); u,pv=stats.mannwhitneyu(s,base)
    res['domains'][c]=dict(n=len(rs),s2=round(float(s.mean()),3),sur=round(float(np.mean([r[1] for r in rs])),3),ent=round(float(np.mean([r[2] for r in rs])),3),
        pct_pos=round(float((s>0).mean()),3),pct_gt4=round(float((s>4).mean()),3),p_vs_all=float(f'{pv:.2g}'))
# pairwise tests
res['pairs']={}
for a,b in [('food_drink','pastoral'),('household','pastoral'),('urban_industrial','pastoral'),('urban_industrial','sea_water'),('food_drink','household')]:
    x=[r[0] for r in by[a]];y=[r[0] for r in by[b]];res['pairs'][f'{a}>{b}']=dict(diff=round(np.mean(x)-np.mean(y),3),p=float(f'{stats.mannwhitneyu(x,y)[1]:.2g}'))
# era
res['era']={}
for c in ['food_drink','household','urban_industrial','pastoral']:
    e=collections.defaultdict(list)
    for r in by[c]: e[r[3]].append(r[0])
    res['era'][c]={k:(len(v),round(float(np.mean(v)),2)) for k,v in sorted(e.items()) if len(v)>=8}
# top words
wd=collections.defaultdict(list)
for c,rs in by.items():
    for r in rs: wd[(c,r[5])].append(r[0])
res['top_words']=sorted([(c,w,len(v),round(float(np.mean(v)),2)) for (c,w),v in wd.items() if len(v)>=8],key=lambda x:-x[3])[:12]
res['bottom_words']=sorted([(c,w,len(v),round(float(np.mean(v)),2)) for (c,w),v in wd.items() if len(v)>=8],key=lambda x:x[3])[:12]
# entropy-matched: regress s2 on entropy over all tokens, compare domain residuals
ent=np.array([r[2] for r in allc]); b=np.polyfit(ent,base,1)
res['resid']={c:round(float(np.mean([r[0]-np.polyval(b,r[2]) for r in rs])),3) for c,rs in by.items()}
json.dump(res,open('results/domestic_vs_nature_lexicon_s2.json','w'),indent=1)
print(json.dumps(res,indent=1))
