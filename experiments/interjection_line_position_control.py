"""Follow-up to interjection_exclamation_s2: control for line-initial position and BPE fragments.
Baseline = mean S2 within (integer-entropy bin x line-initial flag). Interjection must be a whole word
(next token does not continue it)."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
INT={"o","oh","ah","alas","lo","hark","ha","hush","fie","behold","ay","aye","hail","ho","hey"}
rows=[]  # (entropy,s2,lineinit,isint,word)
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t.get("p_newline",0)>=0.9 or t["token"].strip()=="" : continue
        raw=t["token"]; prev=T[i-1]["token"] if i else "\n"
        li = (i==0) or prev.endswith("\n") or not raw.startswith(" ")and prev.strip()=="" 
        li = (i==0) or prev=="\n" or prev.endswith("\n")
        nxt=T[i+1]["token"] if i+1<len(T) else " "
        whole = (not nxt[0].isalpha()) if nxt else True   # continuation = alpha without leading space
        w=raw.strip().lower().strip(",.;:!?")
        # a fragment: raw lacks leading space and not line-initial -> continuation of previous word
        frag = (not raw.startswith(" ")) and not li and i>0 and raw[0].isalpha()
        isint = w in INT and whole and not frag
        rows.append((t["entropy"],t["s2"],li,isint,w))
bins=defaultdict(list)
for h,s,li,_,_ in rows: bins[(int(h),li)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def prem(rs): return [s-bm[(int(h),li)] for h,s,li,_,_ in rs]
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
print("N",len(rows),"line-initial share",sum(r[2] for r in rows)/len(rows))
print("baseline S2 line-initial %.2f mid %.2f"%(st.mean(r[1] for r in rows if r[2]),st.mean(r[1] for r in rows if not r[2])))
for label,sel in [("interj ALL",lambda r:r[3]),("interj line-initial",lambda r:r[3] and r[2]),("interj mid-line",lambda r:r[3] and not r[2])]:
    rs=[r for r in rows if sel(r)]; d=prem(rs); lo,hi=ci(d)
    print(f"{label:<22} n={len(rs):>4} S2={st.mean(r[1] for r in rs):+.2f} H={st.mean(r[0] for r in rs):.2f} matched={st.mean(d):+.2f} CI[{lo:+.2f},{hi:+.2f}]")
byw=defaultdict(list)
for r in rows:
    if r[3]: byw[r[4]].append(r)
for w,rs in sorted(byw.items(),key=lambda x:-len(x[1])):
    if len(rs)>=6:
        d=prem(rs); print(f"  {w:<7} n={len(rs):>3} init={sum(r[2] for r in rs):>3} matched={st.mean(d):+.2f}")
# control: non-interjection capitalized/line-initial words matched baseline already ~0 by construction
