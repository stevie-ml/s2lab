"""Love/desire, violence/pain, and place/urban vocabulary: entropy-matched S2 premium."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
GROUPS={
 "love/desire":"love loved loves loving lover lovers desire kiss kisses kissed passion beloved".split(),
 "hate/anger":"hate hated hatred anger angry rage fury wrath".split(),
 "violence/blood":"blood bleed bled wound wounds knife kill killed murder sword blade".split(),
 "pain/grief":"pain grief sorrow tears weep wept cry cried mourn sad misery".split(),
 "joy/delight":"joy joyful happy glad delight laugh laughed laughter pleasure".split(),
 "city/street":"city cities street streets town road roads window windows room rooms house houses".split(),
 "country/land":"field fields hill hills valley mountain mountains river forest meadow garden".split(),
 "journey/motion":"walk walked go went come came run ran travel journey wander".split(),
}
rows=[]
for p in data:
    for t in p["tokens"]:
        if t.get("p_newline",0)<0.9 and t["token"].strip()!="":
            rows.append((t["entropy"],t["s2"],t["token"].strip().lower().strip(".,;:!?\"'()—-"),p.get("author","?")))
bins=defaultdict(list)
for h,s,*_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
for g,ws in GROUPS.items():
    d=[s-bm[int(h)] for h,s,w,a in rows if w in ws]
    if len(d)<10: continue
    lo,hi=ci(d); out[g]=dict(n=len(d),matched=st.mean(d),ci=[lo,hi])
    per={}
    for w in ws:
        dd=[s-bm[int(h)] for h,s,x,a in rows if x==w]
        if len(dd)>=8: per[w]=(len(dd),round(st.mean(dd),2))
    out[g]["words"]=per
    print(f"{g:15s} n={len(d):4d} matched={st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]\n    {per}")
json.dump(out,open("results/love_violence_place_vocab_s2.json","w"),indent=1)

# era split for affect groups
meta=[p["metadata"] for p in data]
era_rows=defaultdict(lambda: defaultdict(list))
AFF={"love":"love loved loves loving lover lovers beloved".split(),
     "neg-affect":GROUPS["pain/grief"]+GROUPS["hate/anger"],
     "joy":GROUPS["joy/delight"]}
for p in data:
    era=p["metadata"].get("era","?")
    for t in p["tokens"]:
        if t.get("p_newline",0)<0.9 and t["token"].strip()!="":
            w=t["token"].strip().lower().strip(".,;:!?\"'()—-")
            for g,ws in AFF.items():
                if w in ws: era_rows[g][era].append(t["s2"]-bm[int(t["entropy"])])
print("\nERA SPLIT")
eo={}
for g in AFF:
    for era,v in sorted(era_rows[g].items()):
        if len(v)>=8: print(f"{g:11s} {era:14s} n={len(v):3d} {st.mean(v):+.2f}"); eo.setdefault(g,{})[era]=(len(v),st.mean(v))
json.dump(eo,open("results/affect_era_s2.json","w"),indent=1)
