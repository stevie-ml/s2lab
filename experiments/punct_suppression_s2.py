"""Punctuation suppression: positions where GPT-2's top-1 prediction is punctuation (, . ; : ! ? -) but the poet writes a word.
Compare S2, rate by era/author, vs reverse (model expects word, poet punctuates). Excludes p_newline>=0.9 positions and newline tokens."""
import json, statistics as st, re
from collections import defaultdict
D=[p for p in json.load(open("results/corpus_results.json")) if p["metadata"]["language"]=="en"]
P=re.compile(r"^\s*[,.;:!?\-—–]+\s*$")
isp=lambda s: bool(P.match(s))
rows=[];per=[]
for p in D:
    T=p["tokens"]; sup=tot=0; pun=0
    for t in T:
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        a=t.get("alternatives") or []
        if not a: continue
        top=a[0]["token"]; tot+=1
        actual_p=isp(t["token"]); 
        if isp(top) and not actual_p:
            sup+=1; rows.append(dict(era=p["metadata"]["era"],au=p["metadata"]["author"],s2=t["s2"],ptop=a[0]["prob"],tok=t["token"],top=top,rank=t["rank"]))
    per.append(dict(era=p["metadata"]["era"],au=p["metadata"]["author"],rate=sup/max(tot,1),n=tot,title=p["metadata"]["title"],s2=p["summary"]["avg_s2"]))
allS2=[t["s2"] for p in D for t in p["tokens"] if t["token"].strip() and t.get("p_newline",0)<0.9]
out=dict(n_sup=len(rows),mean_s2_sup=round(st.mean(r["s2"] for r in rows),3),mean_s2_all=round(st.mean(allS2),3),
  mean_ptop=round(st.mean(r["ptop"] for r in rows),3))
# by top punctuation
bt=defaultdict(list)
for r in rows: bt[r["top"].strip()].append(r["s2"])
out["by_top_punct"]={k:(len(v),round(st.mean(v),2)) for k,v in sorted(bt.items(),key=lambda x:-len(x[1]))[:6]}
# what poets write instead
wc=defaultdict(int)
for r in rows: wc[r["tok"].strip().lower()]+=1
out["top_replacements"]=sorted(wc.items(),key=lambda x:-x[1])[:15]
# era
be=defaultdict(list)
for x in per: be[x["era"]].append(x["rate"])
out["era_rate"]={e:(len(v),round(100*st.mean(v),2)) for e,v in sorted(be.items(),key=lambda x:-st.mean(x[1])) if len(v)>=8}
ba=defaultdict(list)
for x in per: ba[x["au"]].append(x["rate"])
a=[(k,len(v),round(100*st.mean(v),2)) for k,v in ba.items() if len(v)>=4]; a.sort(key=lambda x:-x[2])
out["author_top"]=a[:8]; out["author_bottom"]=a[-8:]
# poem-level corr rate vs avg_s2
import numpy as np
r=np.corrcoef([x["rate"] for x in per],[x["s2"] for x in per])[0,1]; out["corr_rate_vs_poem_s2"]=round(float(r),3)
# split by high-confidence (ptop>0.5)
hi=[r["s2"] for r in rows if r["ptop"]>0.5]; lo=[r["s2"] for r in rows if r["ptop"]<=0.5]
out["hi_conf"]=(len(hi),round(st.mean(hi),2)) if hi else None; out["lo_conf"]=(len(lo),round(st.mean(lo),2))
out["overall_rate_pct"]=round(100*len(rows)/sum(x["n"] for x in per),2)
print(json.dumps(out,indent=1,ensure_ascii=False)); json.dump(out,open("results/punct_suppression_s2.json","w"),indent=1,ensure_ascii=False)
