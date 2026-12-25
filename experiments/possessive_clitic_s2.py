"""
Possessive 's and clitics: does the possessed noun (the token after 's) carry a
S2 premium, vs. the clitic itself and vs. entropy-matched baseline?
Also: clitic types ('s, 'd, 't, 'm, 'll, 've, 're) S2/entropy, and per-poet contraction rate vs mean S2.
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data = json.load(open("results/corpus_results.json"))
CL = ["'s","'d","'t","'m","'ll","'ve","'re"]
def ok(t): return t.get("p_newline",0) < 0.9
rows = defaultdict(list); nxt = defaultdict(list)
allt = []
for p in data:
    toks = [t for t in p["tokens"] if ok(t)]
    for i,t in enumerate(toks):
        allt.append((t["entropy"], t["s2"], p["metadata"]["author"]))
        k = t["token"].strip()
        if k in CL:
            rows[k].append((t["entropy"], t["s2"], p["metadata"]["author"]))
            if i+1 < len(toks) and toks[i+1]["token"].startswith(" "):
                nxt[k].append((toks[i+1]["entropy"], toks[i+1]["s2"], p["metadata"]["author"]))
base = st.mean(s for _,s,_ in allt)
bins = defaultdict(list)
for h,s,_ in allt: bins[int(h)].append(s)
def matched(rs):
    return st.mean(s - st.mean(bins[int(h)]) for h,s,_ in rs if bins[int(h)])
def boot(rs, n=1000):
    ds = [s - st.mean(bins[int(h)]) for h,s,_ in rs]
    ms = sorted(st.mean(random.choices(ds,k=len(ds))) for _ in range(n))
    return ms[25], ms[975]
out = {"baseline": base, "n_tokens": len(allt)}
print(f"baseline S2 {base:.2f}, N={len(allt)}")
print(f"{'clitic':<6}{'n':>5}{'S2':>7}{'H':>7}{'matched':>9} | next-tok n  S2   matched  CI")
for k in CL:
    r = rows[k]; n = nxt[k]
    if len(r) < 10: continue
    lo,hi = boot(n) if len(n)>=10 else (0,0)
    print(f"{k:<6}{len(r):>5}{st.mean(s for _,s,_ in r):>7.2f}{st.mean(h for h,_,_ in r):>7.2f}{matched(r):>9.2f} | {len(n):>5} {st.mean(s for _,s,_ in n):>6.2f} {matched(n):>7.2f} [{lo:.2f},{hi:.2f}]")
    out[k] = dict(n=len(r), s2=st.mean(s for _,s,_ in r), matched=matched(r), nxt_n=len(n), nxt_s2=st.mean(s for _,s,_ in n), nxt_matched=matched(n), ci=[lo,hi])
# within-poet for 's next token
by = defaultdict(list)
for h,s,a in nxt["'s"]: by[a].append(s - st.mean(bins[int(h)]))
pp = {a:st.mean(v) for a,v in by.items() if len(v)>=4}
pos = sum(1 for v in pp.values() if v>0)
print(f"'s next-token matched premium >0 in {pos}/{len(pp)} poets")
out["s_poets_pos"] = [pos,len(pp)]
# poet contraction rate vs mean S2
pr = defaultdict(lambda:[0,0,[]])
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    pr[a][0]+=sum(1 for t in toks if t["token"].strip() in CL); pr[a][1]+=len(toks); pr[a][2]+= [t["s2"] for t in toks]
xs=[];ys=[]
for a,(c,n,s) in pr.items():
    if n>=300: xs.append(c/n); ys.append(st.mean(s))
mx,my=st.mean(xs),st.mean(ys)
r=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/ (len(xs)*st.pstdev(xs)*st.pstdev(ys))
print(f"poet clitic rate vs mean S2: r={r:.2f}, n poets={len(xs)}")
out["rate_r"]=r; out["rate_n"]=len(xs)
json.dump(out, open("results/possessive_clitic_s2.json","w"), indent=1)
