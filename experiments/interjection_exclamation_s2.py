"""Interjections (O, oh, ah, alas, lo, hark...) and exclamation marks: S2 on the form,
on the next token, and entropy-matched premium; plus poem-level exclamation rate vs mean S2."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data = json.load(open("results/corpus_results.json"))
INT = {"o","oh","ah","alas","lo","hark","ha","hush","fie","behold","ay","aye","hail","ho","hey","ahh"}
def ok(t): return t.get("p_newline",0) < 0.9
allt=[]; form=[]; nxt=[]; excl=[]; exnxt=[]; byw=defaultdict(list)
pm=defaultdict(lambda:[0,0,[]])
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    for i,t in enumerate(toks):
        allt.append((t["entropy"],t["s2"]))
    for i,t in enumerate(toks):
        k=t["token"].strip().lower().strip(",.;:!?")
        nx=toks[i+1] if i+1<len(toks) else None
        if k in INT:
            form.append((t["entropy"],t["s2"])); byw[k].append((t["entropy"],t["s2"]))
            if nx: nxt.append((nx["entropy"],nx["s2"]))
        if t["token"].strip()=="!":
            excl.append((t["entropy"],t["s2"]))
            if nx: exnxt.append((nx["entropy"],nx["s2"]))
    c=sum(1 for t in toks if t["token"].strip()=="!")
    pm[p["metadata"].get("title",str(id(p)))] = [c,len(toks),[t["s2"] for t in toks]]
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def m(rs): return st.mean(s-bm[int(h)] for h,s in rs) if rs else float('nan')
def ci(rs,n=1000):
    d=[s-bm[int(h)] for h,s in rs]
    ms=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return ms[25],ms[975]
base=st.mean(s for _,s in allt)
print(f"baseline {base:.2f} N={len(allt)}")
for name,rs in [("interjection form",form),("token after interj",nxt),("'!' mark",excl),("token after '!'",exnxt)]:
    if len(rs)>=10:
        lo,hi=ci(rs); print(f"{name:<20} n={len(rs):>4} S2={st.mean(s for _,s in rs):.2f} H={st.mean(h for h,_ in rs):.2f} matched={m(rs):+.2f} CI[{lo:+.2f},{hi:+.2f}]")
for k,v in sorted(byw.items(), key=lambda x:-len(x[1])):
    if len(v)>=8: print(f"  {k:<8} n={len(v):>3} S2={st.mean(s for _,s in v):.2f} H={st.mean(h for h,_ in v):.2f} matched={m(v):+.2f}")
xs=[];ys=[]
for c,n,s in pm.values():
    if n>=50: xs.append(c/n); ys.append(st.mean(s))
mx,my=st.mean(xs),st.mean(ys)
r=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/(len(xs)*st.pstdev(xs)*st.pstdev(ys))
print(f"poem '!' rate vs poem mean S2: r={r:.2f}, n={len(xs)}")
