"""
Degree words / intensifiers / comparatives: S2 on the form and on the next token.
Entropy-matched (integer bins) premium, artifact-filtered (p_newline<0.9), bootstrap CI,
poet-level sign count of next-token premium.
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data = json.load(open("results/corpus_results.json"))
GROUPS = {
 "very/so/too/quite": {"very","so","too","quite","rather","pretty"},
 "more/most": {"more","most"},
 "less/least": {"less","least"},
 "such/much/many": {"such","much","many"},
 "all/every/each": {"all","every","each"},
 "almost/nearly/scarcely": {"almost","nearly","scarcely","hardly","barely"},
 "ever/never/always": {"ever","never","always","forever"},
 "only/just/even/still": {"only","just","even","still","yet"},
}
def ok(t): return t.get("p_newline",0)<0.9
allt=[]; rows=defaultdict(list); nxt=defaultdict(list)
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    for t in toks: allt.append((t["entropy"],t["s2"]))
    for i in range(len(toks)-1):
        t=toks[i]; n=toks[i+1]
        if not t["token"].startswith(" "): continue
        w=t["token"].strip().lower()
        if not n["token"].startswith(" ") or not n["token"].strip().isalpha(): continue
        for g,ws in GROUPS.items():
            if w in ws:
                rows[g].append((t["entropy"],t["s2"],a)); nxt[g].append((n["entropy"],n["s2"],a))
                rows["w:"+w].append((t["entropy"],t["s2"],a)); nxt["w:"+w].append((n["entropy"],n["s2"],a))
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def m(rs): return st.mean(r[1]-bm[int(r[0])] for r in rs)
def boot(rs,n=1000):
    d=[r[1]-bm[int(r[0])] for r in rs]
    x=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return x[25],x[975]
def poets(rs):
    b=defaultdict(list)
    for r in rs: b[r[2]].append(r[1]-bm[int(r[0])])
    return sum(st.mean(v)>0 for v in b.values()),len(b)
print(f"baseline {st.mean(s for _,s in allt):.2f} N={len(allt)}")
out={}
for k in list(GROUPS)+sorted(x for x in rows if x.startswith("w:") and len(rows[x])>=25):
    r,n=rows[k],nxt[k]
    if len(r)<20: continue
    lo,hi=boot(r); nlo,nhi=boot(n); pp,pn=poets(n)
    print(f"{k:26s} n={len(r):4d} m={m(r):+.2f} [{lo:+.2f},{hi:+.2f}] | next m={m(n):+.2f} [{nlo:+.2f},{nhi:+.2f}] poets+ {pp}/{pn}")
    out[k]=dict(n=len(r),m=m(r),ci=[lo,hi],nxt_m=m(n),nxt_ci=[nlo,nhi],poets_pos=pp,poets=pn)
json.dump(out,open("results/degree_intensifier_s2.json","w"),indent=1)
