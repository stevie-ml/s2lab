"""
Follow-up to degree_intensifier_s2: (a) does 'ever' next-token spike survive conditioning on the preceding word
(for/than/if/as/ever-after...)? (b) 'still' split by next word class (adj/verb/punct-ish vs function).
Entropy-matched premium (integer bins), artifact-filtered, token bootstrap, poet sign counts.
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
def ok(t): return t.get("p_newline",0)<0.9
allt=[]; recs=[]
for p in data:
    toks=[t for t in p["tokens"] if ok(t)]; a=p["metadata"]["author"]
    for t in toks: allt.append((t["entropy"],t["s2"]))
    for i in range(1,len(toks)-1):
        t=toks[i]
        if t["token"].startswith(" ") and t["token"].strip().lower() in("ever","still"):
            n=toks[i+1]
            if not (n["token"].startswith(" ") and n["token"].strip().isalpha()): continue
            recs.append(dict(w=t["token"].strip().lower(),prev=toks[i-1]["token"].strip().lower(),
                nxt=n["token"].strip().lower(),h=t["entropy"],s=t["s2"],nh=n["entropy"],ns=n["s2"],a=a))
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def prem(rs,key="n"):
    return [ (r["ns"]-bm[int(r["nh"])]) if key=="n" else (r["s"]-bm[int(r["h"])]) for r in rs]
def boot(d,n=1000):
    x=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return x[25],x[975]
def row(label,rs):
    if len(rs)<8: return None
    f=prem(rs,"f"); n=prem(rs,"n"); fl,fh=boot(f); nl,nh=boot(n)
    b=defaultdict(list)
    for r,v in zip(rs,n): b[r["a"]].append(v)
    pp=sum(st.mean(v)>0 for v in b.values())
    print(f"{label:34s} n={len(rs):3d} form={st.mean(f):+.2f}[{fl:+.2f},{fh:+.2f}] next={st.mean(n):+.2f}[{nl:+.2f},{nh:+.2f}] poets+ {pp}/{len(b)}")
    return dict(label=label,n=len(rs),form=st.mean(f),form_ci=[fl,fh],nxt=st.mean(n),nxt_ci=[nl,nh],poets_pos=pp,poets=len(b))
out=[]
E=[r for r in recs if r["w"]=="ever"]; S=[r for r in recs if r["w"]=="still"]
print("EVER by previous word")
out.append(row("ever (all)",E))
for pv in ["for","than","if","as","ever","and","that","the","what"]:
    out.append(row(f"  prev={pv}",[r for r in E if r["prev"]==pv]))
out.append(row("  prev in for/than/if/as/ever",[r for r in E if r["prev"] in("for","than","if","as","ever")]))
out.append(row("  prev other",[r for r in E if r["prev"] not in("for","than","if","as","ever")]))
print("EVER next-token: top continuations")
c=defaultdict(int)
for r in E: c[r["nxt"]]+=1
print(sorted(c.items(),key=lambda x:-x[1])[:15])
print("STILL by next word")
FUNC={"the","a","an","and","to","of","in","i","he","she","it","we","they","you","his","her","my","is","was","are","be","as","that","with","on","at","for","by","from","this","there","but","or","not"}
out.append(row("still (all)",S))
out.append(row("  next=function word",[r for r in S if r["nxt"] in FUNC]))
out.append(row("  next=content word",[r for r in S if r["nxt"] not in FUNC]))
out.append(row("  prev=be-form (is/was/are/stand..)",[r for r in S if r["prev"] in("is","was","are","were","be","been","am")]))
out.append(row("  prev=pronoun",[r for r in S if r["prev"] in("i","he","she","it","we","they","you","that","who")]))
out.append(row("  prev=and/but",[r for r in S if r["prev"] in("and","but","yet")]))
json.dump([o for o in out if o],open("results/ever_still_disambiguation_s2.json","w"),indent=1)
