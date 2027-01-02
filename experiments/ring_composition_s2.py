"""Ring composition: do last-line content words that re-use first-line words (bookending) carry different S2
than last-line content words that are new, and than the same kind of re-mention mid-poem?
Filters p_newline>=0.9 positions (stanza-break artifact)."""
import json, re, statistics as st
from collections import defaultdict
data=json.load(open("results/corpus_results.json"))
STOP=set("the a an and or but of to in on at for with by from as is was are were be been it its he she they we you i his her their my your our this that these those not no so if then than when while what who which there here do did does have has had will would can could shall may might me him them us up out all".split())
def wd(t): return re.sub(r"[^a-z]","",t["token"].lower())
def lines_of(toks):
    L=[[]]
    for t in toks:
        if "\n" in t["token"]: 
            if L[-1]: L.append([])
        else: L[-1].append(t)
    return [l for l in L if l]
def ok(t): return t["p_newline"]<0.9 and t["token"].startswith(" ") and len(wd(t))>=3 and wd(t) not in STOP
cats=defaultdict(list); pp=[]; ringscore=[]
for p in data:
    if p["metadata"].get("language")!="en": continue
    L=lines_of(p["tokens"])
    if len(L)<6: continue
    first={wd(t) for t in L[0] if len(wd(t))>=3 and wd(t) not in STOP}
    if not first: continue
    seen_before=set(); 
    # words seen anywhere before the last line
    prior={wd(t) for l in L[:-1] for t in l}
    last=[t for t in L[-1] if ok(t)]
    mid=[t for l in L[1:-1] for t in l if ok(t)]
    n_ring=sum(wd(t) in first for t in last)
    a=[t["s2"] for t in last if wd(t) in first]
    b=[t["s2"] for t in last if wd(t) not in first and wd(t) in prior]
    c=[t["s2"] for t in last if wd(t) not in prior]
    cats["last_line_reuses_first_line"]+=a; cats["last_line_other_prior_word"]+=b; cats["last_line_new_word"]+=c
    # mid-poem: words in line k reusing line 1 words (non-last lines), for baseline
    for l in L[2:-1]:
        for t in l:
            if ok(t) and wd(t) in first: cats["mid_reuses_first_line"].append(t["s2"])
    if last:
        ringscore.append((n_ring>0, st.mean(t["s2"] for t in last), p["metadata"]["author"], p["metadata"]["title"]))
    # within-poem paired: poems having both ring and new words in last line
    if a and c: pp.append(st.mean(a)-st.mean(c))
out={k:{"n":len(v),"mean_s2":st.mean(v),"sd":st.pstdev(v)} for k,v in cats.items()}
r=[x[1] for x in ringscore if x[0]]; nr=[x[1] for x in ringscore if not x[0]]
out["poems_with_ring_mean_lastline_s2"]={"n":len(r),"mean":st.mean(r)}
out["poems_without_ring_mean_lastline_s2"]={"n":len(nr),"mean":st.mean(nr)}
out["paired_poem_diff_reuse_minus_new"]={"n":len(pp),"mean":st.mean(pp),"sd":st.pstdev(pp),"se":st.pstdev(pp)/len(pp)**.5}
print(json.dumps(out,indent=1))
json.dump(out,open("results/ring_composition_s2.json","w"),indent=1)
