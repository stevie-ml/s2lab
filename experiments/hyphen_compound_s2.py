"""Hyphenated compounds: does the hyphen license surprise? Compare the token right after a '-' (compound
second element) and the '-' token itself vs entropy-matched baseline (integer entropy bin)."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t.get("p_newline",0)>=0.9 or t["token"].strip()=="": continue
        raw=t["token"]; prev=T[i-1]["token"] if i else "\n"
        if raw.strip()=="-": kind="hyphen"
        elif prev.strip()=="-" and not raw.startswith(" ") and raw[:1].isalpha():
            pp=T[i-2]["token"] if i>1 else ""
            kind="after_hyphen" if pp[-1:].isalpha() else "other"   # word-internal hyphen vs dash
        else: kind="other"
        rows.append((t["entropy"],t["s2"],kind))
bins=defaultdict(list)
for h,s,_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
print("N",len(rows))
for k in ["hyphen","after_hyphen"]:
    rs=[r for r in rows if r[2]==k]; d=[s-bm[int(h)] for h,s,_ in rs]; lo,hi=ci(d)
    out[k]=dict(n=len(rs),s2=st.mean(r[1] for r in rs),H=st.mean(r[0] for r in rs),matched=st.mean(d),lo=lo,hi=hi)
    print(k,out[k])
json.dump(out,open("results/hyphen_compound_s2.json","w"),indent=1)
