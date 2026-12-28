"""Material-culture vocab (food, drink, clothing, thresholds, music, money) vs entropy-matched baseline S2."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
E={"food":"bread meat apple apples fruit honey salt milk wine-less feast hunger hungry eat eating ate fed cake plum plums grain wheat corn".split(),
"drink":"wine beer ale cup cups drink drinking drank drunk tea coffee thirst thirsty cider".split(),
"clothing":"coat dress shirt shoes shoe hat cloak robe gown silk velvet cloth veil glove gloves boots sleeve collar".split(),
"threshold":"door doors window windows gate gates threshold wall walls roof stair stairs porch hall room rooms chamber key lock".split(),
"music":"song songs sing sang singing music tune melody drum drums bell bells fiddle piano harp lute chord hymn".split(),
"money":"gold silver coin coins money pay paid price cost rich poor wealth debt bought sold buy sell".split()}
lk={w:k for k,v in E.items() for w in v}
data=json.load(open("results/corpus_results.json"))
rows=[]
for p in data:
    for t in p["tokens"]:
        if t.get("p_newline",0)>=0.9 or not t["token"].strip(): continue
        w=t["token"].strip().lower()
        rows.append((t["entropy"],t["s2"],lk.get(w,"other"),w,p["metadata"]["era"]))
bins=defaultdict(list)
for h,s,*_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={"N":len(rows),"base":st.mean(r[1] for r in rows)}
print(out)
for k in list(E)+["all"]:
    rs=[r for r in rows if (r[2]!="other" if k=="all" else r[2]==k)]
    d=[s-bm[int(h)] for h,s,*_ in rs]; lo,hi=ci(d)
    out[k]=dict(n=len(rs),s2=st.mean(r[1] for r in rs),H=st.mean(r[0] for r in rs),matched=st.mean(d),lo=lo,hi=hi)
    print(k,{a:round(b,2) for a,b in out[k].items()})
pw=defaultdict(list)
for h,s,k,w,e in rows:
    if k!="other": pw[(k,w)].append(s-bm[int(h)])
out["words"]={f"{k}:{w}":(len(v),round(st.mean(v),2)) for (k,w),v in pw.items() if len(v)>=15}
print(sorted(out["words"].items(),key=lambda x:-x[1][1]))
json.dump(out,open("results/material_culture_vocabulary_s2.json","w"),indent=1)
