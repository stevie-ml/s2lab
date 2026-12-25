"""Relative pronouns / wh-words: S2 and entropy-matched premium for the wh-token itself and the token after it."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data = json.load(open("results/corpus_results.json"))
WH = ["who","whom","whose","which","that","where","when","whence","whither","what","while","whereof","wherein"]
def ok(t): return t.get("p_newline",0) < 0.9
allt=[]; rows=defaultdict(list); nxt=defaultdict(list)
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]
    a=p["metadata"]["author"]
    for i,t in enumerate(toks):
        allt.append((t["entropy"],t["s2"]))
        k=t["token"].strip().lower()
        if k in WH and t["token"].startswith(" "):
            rows[k].append((t["entropy"],t["s2"],a))
            if i+1<len(toks) and toks[i+1]["token"].startswith(" "):
                nxt[k].append((toks[i+1]["entropy"],toks[i+1]["s2"],a))
base=st.mean(s for _,s in allt); bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
def ds(rs): return [s-st.mean(bins[int(r[0])]) for r in [(h,s) for h,s,*_ in rs] for s in [r[1]]]
def boot(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
print(f"baseline {base:.2f} N={len(allt)}")
print(f"{'wh':<8}{'n':>5}{'S2':>7}{'H':>6}{'match':>7} | {'nxtS2':>6}{'nxtM':>7} CI")
out={"baseline":base}
for k in WH:
    r=rows[k]
    if len(r)<15: continue
    d=ds(r); n=ds(nxt[k]); lo,hi=boot(n)
    print(f"{k:<8}{len(r):>5}{st.mean(s for _,s,_ in r):>7.2f}{st.mean(h for h,_,_ in r):>6.2f}{st.mean(d):>7.2f} | {st.mean(s for _,s,_ in nxt[k]):>6.2f}{st.mean(n):>7.2f} [{lo:.2f},{hi:.2f}]")
    out[k]=dict(n=len(r),s2=st.mean(s for _,s,_ in r),matched=st.mean(d),nxt_matched=st.mean(n),ci=[lo,hi])
    by=defaultdict(list)
    for (h,s,a) in nxt[k]: by[a].append(s-st.mean(bins[int(h)]))
    pp={a:st.mean(v) for a,v in by.items() if len(v)>=3}
    out[k]["poets_pos"]=[sum(v>0 for v in pp.values()),len(pp)]
    print(f"        next-token premium>0 in {out[k]['poets_pos'][0]}/{out[k]['poets_pos'][1]} poets")
json.dump(out,open("results/relative_wh_s2.json","w"),indent=1)
