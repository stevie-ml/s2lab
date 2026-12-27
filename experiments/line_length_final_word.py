"""Does line length modulate S2 of the line-final word? Baseline = mean S2 within integer-entropy bin x final-flag."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
lines=[]
for p in data:
    cur=[]
    for t in p["tokens"]:
        raw=t["token"]
        if "\n" in raw:
            if cur: lines.append(cur)
            cur=[]; continue
        if raw.strip()=="" : continue
        cur.append(t)
    if cur: lines.append(cur)
lines=[l for l in lines if len(l)>=2]
bins=defaultdict(list)
for l in lines:
    for i,t in enumerate(l): bins[(int(t["entropy"]),i==len(l)-1)].append(t["s2"])
bm={k:st.mean(v) for k,v in bins.items()}
def prem(t,fin): return t["s2"]-bm[(int(t["entropy"]),fin)]
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
B=[(2,3),(4,5),(6,7),(8,9),(10,11),(12,14),(15,99)]
out={}
print("N lines",len(lines))
print("| len | n | final S2 | final H | final matched [CI] | non-final mean S2 | non-final matched |")
for lo_,hi_ in B:
    ls=[l for l in lines if lo_<=len(l)<=hi_]
    if len(ls)<30: continue
    f=[l[-1] for l in ls]; nf=[t for l in ls for t in l[:-1]]
    d=[prem(t,True) for t in f]; a,b=ci(d); dn=[prem(t,False) for t in nf]
    out[f"{lo_}-{hi_}"]=dict(n=len(ls),s2=st.mean(t["s2"] for t in f),H=st.mean(t["entropy"] for t in f),matched=st.mean(d),lo=a,hi=b,nf_s2=st.mean(t["s2"] for t in nf),nf_matched=st.mean(dn))
    print(f"| {lo_}-{hi_} | {len(ls)} | {out[f'{lo_}-{hi_}']['s2']:+.2f} | {out[f'{lo_}-{hi_}']['H']:.2f} | {st.mean(d):+.2f} [{a:+.2f},{b:+.2f}] | {out[f'{lo_}-{hi_}']['nf_s2']:+.2f} | {st.mean(dn):+.2f} |")
x=[len(l) for l in lines]; y=[l[-1]["s2"] for l in lines]
mx,my=st.mean(x),st.mean(y)
r=sum((a-mx)*(b-my) for a,b in zip(x,y))/(len(x)*st.pstdev(x)*st.pstdev(y)); print("r(len, final s2)=",round(r,3))
out["r"]=r
json.dump(out,open("results/line_length_final_word.json","w"),indent=1)
