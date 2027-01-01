"""Repeat-lag curve: S2/surprisal of a repeated word vs tokens since its previous occurrence in the poem.
Controls: word frequency-free within-word comparison (each word's repeat vs its own first occurrence)."""
import json, re, statistics as st
from collections import defaultdict
data=json.load(open("results/corpus_results.json"))
STOP=set("the a an and or but of to in on at for with by from as is was are were be been it its he she they we you i his her their my your our this that these those not no so if then than when while what who which there here do did does have has had will would can could shall may might me him them us up out all".split())
bins=[(1,5),(6,15),(16,40),(41,100),(101,10**6)]
def b(l):
    for i,(lo,hi) in enumerate(bins):
        if lo<=l<=hi: return i
rep=defaultdict(list); first=[]; pairs=defaultdict(list); wordfirst={}
for pi,p in enumerate(data):
    last={}; firstval={}
    for t in p["tokens"]:
        w=re.sub(r"[^a-z]","",t["token"].lower())
        if len(w)<3 or w in STOP or not t["token"].startswith(" "): continue
        pos=t["position"]
        if w in last:
            lag=pos-last[w]; k=b(lag)
            rep[k].append((t["s2"],t["surprisal"],t["entropy"]))
            pairs[k].append(t["s2"]-firstval[w])
        else:
            first.append((t["s2"],t["surprisal"],t["entropy"])); firstval[w]=t["s2"]
        last[w]=pos
m=lambda L,i:st.mean(x[i] for x in L)
out={"first":{"n":len(first),"s2":m(first,0),"surp":m(first,1),"ent":m(first,2)}}
lines=["| lag (tokens) | n | mean S2 | surprisal | entropy | S2 minus own first-occurrence S2 |","|---|---|---|---|---|---|"]
lines.append(f"| first mention | {len(first)} | {m(first,0):.2f} | {m(first,1):.2f} | {m(first,2):.2f} | - |")
for k,(lo,hi) in enumerate(bins):
    L=rep[k]; lab=f"{lo}-{hi}" if hi<10**6 else f">{lo-1}"
    d=st.mean(pairs[k]); out[lab]={"n":len(L),"s2":m(L,0),"surp":m(L,1),"ent":m(L,2),"delta_vs_first":d}
    lines.append(f"| {lab} | {len(L)} | {m(L,0):.2f} | {m(L,1):.2f} | {m(L,2):.2f} | {d:+.2f} |")
print("\n".join(lines)); json.dump(out,open("results/repeat_lag_s2.json","w"),indent=1)
