"""Line-break predictability: for each line-ending '\n' token, how much probability did GPT-2 put on a break (p_newline)?
Does an unexpected break (low p) predict S2 of the next line's first word, or of the last word before the break?
Compare by era and test enjambment-like unexpected breaks vs punctuation-terminated breaks."""
import json, math, statistics as st
from collections import defaultdict
data=json.load(open("results/corpus_results.json"))
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
def sp(a,b):
    ra,rb=rank(a),rank(b);ma,mb=st.mean(ra),st.mean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/(sum((x-ma)**2 for x in ra)**.5*sum((y-mb)**2 for y in rb)**.5)
rows=[]
for p in data:
    T=p["tokens"]; era=p["metadata"]["era"]; a=p["metadata"]["author"]
    for i in range(1,len(T)-1):
        if T[i]["token"]=="\n" and T[i-1]["token"].strip() not in ("","\n"):
            prev=T[i-1]["token"].strip()
            punct=prev[-1] in ".,;:!?—-\"')"
            rows.append(dict(era=era,a=a,p=T[i]["p_newline"],lp=math.log10(max(T[i]["p_newline"],1e-6)),
              brk_s2=T[i]["s2"],prev_s2=T[i-1]["s2"],next_s2=T[i+1]["s2"],punct=punct))
print("line breaks",len(rows))
out={"n":len(rows)}
for name,sel in (("punct",True),("no_punct",False)):
    R=[r for r in rows if r["punct"]==sel]
    out[name]={"n":len(R),"median_p":st.median(r["p"] for r in R),"mean_lp":st.mean(r["lp"] for r in R),
               "mean_next_s2":st.mean(r["next_s2"] for r in R),"mean_prev_s2":st.mean(r["prev_s2"] for r in R)}
    print(name,out[name])
for name,sel in (("punct",True),("no_punct",False),("all",None)):
    R=[r for r in rows if sel is None or r["punct"]==sel]
    for k in ("next_s2","prev_s2","brk_s2"):
        out[f"rho_lp_{k}_{name}"]=sp([r["lp"] for r in R],[r[k] for r in R]); print(name,"rho(logp_break,%s)=%.3f"%(k,out[f"rho_lp_{k}_{name}"]))
# quartiles of break probability
qs=sorted(r["lp"] for r in rows); cuts=[qs[len(qs)*k//4] for k in (1,2,3)]
print("cuts",cuts)
bins=defaultdict(list)
for r in rows: bins[sum(r["lp"]>c for c in cuts)].append(r)
out["quartiles"]={}
for q in sorted(bins):
    R=bins[q]; out["quartiles"][q]={"n":len(R),"lp":st.mean(r["lp"] for r in R),"next_s2":st.mean(r["next_s2"] for r in R),"prev_s2":st.mean(r["prev_s2"] for r in R),"punct_frac":st.mean(r["punct"] for r in R)}
    print("Q%d"%q,out["quartiles"][q])
by=defaultdict(list)
for r in rows: by[r["era"]].append(r)
out["era"]={}
for e,R in sorted(by.items()):
    if len(R)<100: continue
    out["era"][e]={"n":len(R),"median_p":st.median(r["p"] for r in R),"no_punct_frac":1-st.mean(r["punct"] for r in R),"mean_lp":st.mean(r["lp"] for r in R)}
    print(e,out["era"][e])
pa=defaultdict(list)
for r in rows: pa[r["a"]].append(r["lp"])
pl=sorted(((st.mean(v),a,len(v)) for a,v in pa.items() if len(v)>=150))
out["poet_lowest"]=pl[:5]; out["poet_highest"]=pl[-5:]
print("least predictable breaks",pl[:5]); print("most predictable",pl[-5:])
json.dump(out,open("results/linebreak_predictability_s2.json","w"),indent=1)
