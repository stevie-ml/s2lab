"""Follow-up to clause_position_s2: is the post-delimiter S2 premium robust to poet clustering?
First whole word after each delimiter vs. other words, within-poet differences; poet-level bootstrap;
function-word-stripped check."""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
DEL=set(',;:.!?—–-')
FUNC=set("the a an of and to in that is it i you he she we they my his her your our their with for on at by as but or not be was were are this these those from so if then than what who which when where how there have had has do did".split())
rows=[]  # author, delim, isfirst, s2, isfunc
for p in d:
    a=p['metadata']['author']; k=0; dl=None
    for t in p['tokens']:
        tk=t['token']
        if '\n' in tk or (tk.strip() and all(c in DEL for c in tk.strip())):
            k=0; dl='newline' if '\n' in tk else ('hyphen' if tk.strip()[0] in '-–' else 'dash' if tk.strip()[0]=='—' else 'period' if tk.strip()[0] in '.!?' else tk.strip()[0]); continue
        if not tk.startswith(' ') or not re.fullmatch(r"[A-Za-z']+",tk.strip()): continue
        k+=1
        rows.append((a,dl,k==1,t['s2'],tk.strip().lower() in FUNC))
res={'n':len(rows)}
groups={'hard_stop':('period',),'hyphen':('hyphen',),'dash':('dash',),'semicolon':(';',),'comma':(',',),'newline':('newline',)}
auth=collections.defaultdict(list)
for r in rows: auth[r[0]].append(r)
rng=np.random.default_rng(0)
for g,ds in groups.items():
    for sub,filt in (('all',lambda r:True),('content',lambda r:not r[4])):
        per={}
        for a,rs in auth.items():
            f=[r[3] for r in rs if r[1] in ds and r[2] and filt(r)]
            o=[r[3] for r in rs if not r[2] and filt(r)]
            if len(f)>=3 and len(o)>=30: per[a]=(np.mean(f)-np.mean(o),len(f))
        if len(per)<5: continue
        diffs=np.array([v[0] for v in per.values()]); w=np.array([v[1] for v in per.values()],float)
        wm=(diffs*w).sum()/w.sum()
        bs=[]
        keys=list(per)
        for _ in range(2000):
            idx=rng.integers(0,len(keys),len(keys)); bs.append((diffs[idx]*w[idx]).sum()/w[idx].sum())
        pos=(diffs>0).sum()
        # pooled
        f=[r[3] for r in rows if r[1] in ds and r[2] and filt(r)]
        res[f'{g}_{sub}']=dict(poets=len(per),n_first=int(w.sum()),pooled_first=round(float(np.mean(f)),3),within_poet_diff=round(float(wm),3),ci95=[round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)],poets_positive=f'{pos}/{len(per)}')
# top contributors to hyphen
hy=collections.Counter(r[0] for r in rows if r[1]=='hyphen' and r[2])
res['hyphen_top_poets']=hy.most_common(5)
json.dump(res,open('results/clause_start_poet_control.json','w'),indent=1); print(json.dumps(res,indent=1))
