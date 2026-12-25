"""
Copula vs auxiliary 'be'/'have'/'do': does S2 on the form, and on the following token,
differ by role? Role inferred from next word: be + (-ing|-ed|-en) => auxiliary; else copula/main.
Entropy-matched (integer bins) premium, artifact-filtered (p_newline<0.9).
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data = json.load(open("results/corpus_results.json"))
BE={"is","are","was","were","am","be","been","being"}
HAVE={"have","has","had"}
DO={"do","does","did"}
def ok(t): return t.get("p_newline",0)<0.9
def verbal(w): return len(w)>4 and (w.endswith("ing") or w.endswith("ed") or w.endswith("en"))
allt=[]; rows=defaultdict(list); nxt=defaultdict(list)
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    for i,t in enumerate(toks):
        allt.append((t["entropy"],t["s2"]))
        w=t["token"].strip().lower()
        if i+1>=len(toks): continue
        n=toks[i+1]; nw=n["token"].strip().lower()
        if not n["token"].startswith(" ") or not nw.isalpha(): continue
        fam = "be" if w in BE else "have" if w in HAVE else "do" if w in DO else None
        if not fam or not t["token"].startswith(" ") and i>0 and False: continue
        if not fam: continue
        role = "aux" if verbal(nw) else "cop/main"
        k=(fam,role)
        rows[k].append((t["entropy"],t["s2"],a)); nxt[k].append((n["entropy"],n["s2"],a))
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def m(rs): return st.mean(s-bm[int(h)] for h,s,*_ in rs)
def boot(rs,n=1000):
    d=[s-bm[int(h)] for h,s,*_ in rs]
    x=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return x[25],x[975]
print(f"baseline {st.mean(s for _,s in allt):.2f} N={len(allt)}")
out={}
for k in sorted(rows):
    r,n=rows[k],nxt[k]
    if len(r)<20: continue
    lo,hi=boot(n)
    print(k,len(r),f"H={st.mean(h for h,*_ in r):.2f} S2={st.mean(s for _,s,_ in r):.2f} m={m(r):.2f} | next S2={st.mean(s for _,s,_ in n):.2f} m={m(n):.2f} CI[{lo:.2f},{hi:.2f}]")
    out["/".join(k)]=dict(n=len(r),s2=st.mean(s for _,s,_ in r),m=m(r),nxt_m=m(n),ci=[lo,hi])
# pooled aux vs cop
for role in ("aux","cop/main"):
    r=[x for k in rows if k[1]==role for x in nxt[k]]
    lo,hi=boot(r); print("pooled next",role,len(r),f"m={m(r):.2f} CI[{lo:.2f},{hi:.2f}]")
    out["pooled_next_"+role]=dict(n=len(r),m=m(r),ci=[lo,hi])
json.dump(out,open("results/copula_auxiliary_s2.json","w"),indent=1)
# Control: -ing/-ed/-en words NOT preceded by be/have forms (same selection on the token's own shape)
ctrl=[]
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    for i in range(1,len(toks)):
        t=toks[i]; w=t["token"].strip().lower()
        if t["token"].startswith(" ") and w.isalpha() and verbal(w):
            pw=toks[i-1]["token"].strip().lower()
            if pw not in BE|HAVE: ctrl.append((t["entropy"],t["s2"]))
lo,hi=boot(ctrl); print("control verbal-shape words after non-be/have",len(ctrl),f"m={m(ctrl):.2f} CI[{lo:.2f},{hi:.2f}]")
out["control_verbal_other"]=dict(n=len(ctrl),m=m(ctrl),ci=[lo,hi])
json.dump(out,open("results/copula_auxiliary_s2.json","w"),indent=1)
