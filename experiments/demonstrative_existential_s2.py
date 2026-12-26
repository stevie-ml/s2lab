"""
Demonstratives (this/that/these/those) and existential/locative 'there' / expletive 'it':
S2 on the form and on the next token. Entropy-matched (integer bins) premium, artifact-filtered.
Role heuristics: 'there'+be-form => existential; other 'there' => locative.
this/these/those followed by alpha word => determiner use; 'that' excluded from determiner (ambiguous) and handled separately.
"it"+be-form => expletive/copular-it candidate vs other 'it'.
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
BE={"is","are","was","were","am","be","been","being","'s","s"}
def ok(t): return t.get("p_newline",0)<0.9
allt=[]; rows=defaultdict(list); nxt=defaultdict(list)
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    for t in toks: allt.append((t["entropy"],t["s2"]))
    for i,t in enumerate(toks[:-1]):
        if not t["token"].startswith(" ") and i>0: continue
        w=t["token"].strip().lower(); n=toks[i+1]; nw=n["token"].strip().lower()
        if w in("this","these","those"): k=("dem-"+w)
        elif w=="that": k="that"
        elif w=="there": k="there-exist" if nw in BE else "there-loc"
        elif w=="it": k="it+be" if nw in BE else "it-other"
        elif w=="here": k="here"
        else: continue
        rows[k].append((t["entropy"],t["s2"],a)); nxt[k].append((n["entropy"],n["s2"],a))
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def m(rs): return st.mean(s-bm[int(h)] for h,s,*_ in rs)
def boot(rs,n=1000):
    d=[s-bm[int(h)] for h,s,*_ in rs]
    x=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return x[25],x[975]
print(f"baseline S2 {st.mean(s for _,s in allt):.2f} N={len(allt)}")
out={}
for k in sorted(rows):
    r,n=rows[k],nxt[k]
    if len(r)<20: continue
    lo,hi=boot(r); nlo,nhi=boot(n)
    # poet consistency of next-token premium
    byp=defaultdict(list)
    for h,s,a in n: byp[a].append(s-bm[int(h)])
    pos=sum(1 for v in byp.values() if st.mean(v)>0); tot=len(byp)
    print(f"{k:12s} n={len(r):5d} H={st.mean(h for h,*_ in r):.2f} S2={st.mean(s for _,s,_ in r):.2f} m={m(r):+.2f}[{lo:+.2f},{hi:+.2f}] | next m={m(n):+.2f}[{nlo:+.2f},{nhi:+.2f}] poets+ {pos}/{tot}")
    out[k]=dict(n=len(r),H=st.mean(h for h,*_ in r),s2=st.mean(s for _,s,_ in r),m=m(r),ci=[lo,hi],nxt_m=m(n),nxt_ci=[nlo,nhi],poets_pos=pos,poets=tot)
json.dump(out,open("results/demonstrative_existential_s2.json","w"),indent=1)
