"""Control for decay_ing_ly_s2: does rank decay appear for a suffix class with no frame-licensing role (-ous/-ness/-tion/-ful)?"""
import json,re,numpy as np,collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
rows=[]
for pi,p in enumerate(d):
    T=p['tokens'];k=0
    for i,t in enumerate(T):
        w=t['token'].strip().lower()
        if not t['token'].startswith(' ') or t.get('p_newline',0)>=0.9 or not re.fullmatch(r"[a-z]+",w) or len(w)<5: continue
        if i+1<len(T) and not T[i+1]['token'].startswith((' ','\n')) and re.match(r"[A-Za-z]",T[i+1]['token']): continue
        if re.search(r'(ous|ness|tion|ful)$',w): k+=1;rows.append((pi,k,t['s2']))
res={'n':len(rows)}
for lo,hi in [(1,1),(2,2),(3,3),(4,5),(6,99)]:
    s=[r[2] for r in rows if lo<=r[1]<=hi];res[f'{lo}-{hi}']=(len(s),round(float(np.mean(s)),2))
by=collections.defaultdict(list)
for pi,k,s in rows: by[pi].append(s)
xs=[];ys=[]
for L in by.values():
    if len(L)>=4:
        lr=np.log(np.arange(1,len(L)+1));xs+=list(lr-lr.mean());ys+=list(np.array(L)-np.mean(L))
res['slope']=round(float(np.polyfit(xs,ys,1)[0]),2);res['poems_ge4']=sum(1 for L in by.values() if len(L)>=4)
json.dump(res,open('results/decay_control_s2.json','w'),indent=1);print(res)
