"""Follow-up to interjection_line_position_control: does the line break license coordinating/adversative
conjunctions? Baseline = mean S2 within (integer-entropy bin x line-initial flag); premium = S2 - baseline."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
CONJ={"and","but","yet","or","nor","for","so","while","though","although","if","when","as","because","till","until","unless","than","that"}
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t.get("p_newline",0)>=0.9 or t["token"].strip()=="": continue
        raw=t["token"]; prev=T[i-1]["token"] if i else "\n"
        li=(i==0) or prev.endswith("\n")
        frag=(not raw.startswith(" ")) and not li and raw[0].isalpha()
        w=raw.strip().lower()
        nxt=T[i+1]["token"] if i+1<len(T) else " "
        whole=(not nxt[:1].isalpha()) or nxt.startswith(" ")
        rows.append((t["entropy"],t["s2"],li,w if (w in CONJ and not frag and whole) else None))
bins=defaultdict(list)
for h,s,li,_ in rows: bins[(int(h),li)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def prem(rs): return [s-bm[(int(h),li)] for h,s,li,_ in rs]
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
print("N",len(rows))
print("| word | pos | n | S2 | H | matched | CI |")
for w in sorted(CONJ, key=lambda x:-sum(1 for r in rows if r[3]==x)):
    for lab,f in [("init",True),("mid",False)]:
        rs=[r for r in rows if r[3]==w and r[2]==f]
        if len(rs)<15: continue
        d=prem(rs); lo,hi=ci(d)
        out[f"{w}_{lab}"]=dict(n=len(rs),s2=st.mean(r[1] for r in rs),H=st.mean(r[0] for r in rs),matched=st.mean(d),lo=lo,hi=hi)
        print(f"| {w} | {lab} | {len(rs)} | {st.mean(r[1] for r in rs):+.2f} | {st.mean(r[0] for r in rs):.2f} | {st.mean(d):+.2f} | [{lo:+.2f},{hi:+.2f}] |")
for lab,f in [("ALL init",True),("ALL mid",False)]:
    rs=[r for r in rows if r[3] and r[2]==f]; d=prem(rs); lo,hi=ci(d)
    print(f"{lab}: n={len(rs)} matched={st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]")
    out[lab]=dict(n=len(rs),matched=st.mean(d),lo=lo,hi=hi)
json.dump(out,open("results/conjunction_line_position_control.json","w"),indent=1)
