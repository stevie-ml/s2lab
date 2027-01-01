"""Weak line endings: line-final word is a function word (prep/article/conj/aux/pronoun) vs content word.
Compare S2 of the final word, S2 of next line opener, break probability, by era. Control: same words mid-line."""
import json, math, statistics as st
from collections import defaultdict
data=json.load(open("results/corpus_results.json"))
FW=set("a an the and or but nor of in on at to for from with by as if that which who whom whose than so yet into upon over under through is are was were be been am do does did have has had will would shall should can could may might must not no my thy his her its our their your me him them us it he she we they you i this these those there when while where what".split())
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
rows=[];mid=defaultdict(list);endw=defaultdict(list)
for p in data:
    T=p["tokens"];era=p["metadata"]["era"];au=p["metadata"]["author"]
    for i in range(1,len(T)-1):
        t=T[i]["token"]
        if t=="\n":
            w=T[i-1]["token"].strip()
            if not w or not w[-1].isalpha(): continue   # alphabetic ending only (no punctuation)
            wl=w.lower()
            rows.append(dict(era=era,a=au,w=wl,fw=wl in FW,s2=T[i-1]["s2"],pn=T[i]["p_newline"],nxt=T[i+1]["s2"]))
        elif t.strip().isalpha() and T[i+1]["token"]!="\n":
            wl=t.strip().lower()
            if wl in FW and T[i]["token"].startswith(" "): mid[wl].append(T[i]["s2"])
F=[r for r in rows if r["fw"]];C=[r for r in rows if not r["fw"]]
out={"n_alpha_endings":len(rows),"n_function":len(F),"n_content":len(C)}
for nm,R in (("function",F),("content",C)):
    out[nm]={k:st.mean(r[k] for r in R) for k in ("s2","nxt")}
    out[nm]["median_pn"]=st.median(r["pn"] for r in R)
# matched control: each function word's line-final S2 vs its own mid-line mean
diffs=[];per={}
cnt=defaultdict(list)
for r in F: cnt[r["w"]].append(r["s2"])
for w,v in cnt.items():
    if len(v)>=15 and len(mid[w])>=50:
        per[w]=(len(v),st.mean(v),st.mean(mid[w]))
        diffs.append(st.mean(v)-st.mean(mid[w]))
out["per_word"]=per
out["mean_end_minus_mid_function"]=st.mean(diffs);out["n_words"]=len(diffs)
out["frac_words_end_higher"]=sum(d>0 for d in diffs)/len(diffs)
# sign-test-ish bootstrap over poems not needed; poet-level
pa=defaultdict(lambda:[0,0])
for r in rows: pa[r["a"]][0]+=1; pa[r["a"]][1]+=r["fw"]
pl=sorted(((v[1]/v[0],a,v[0]) for a,v in pa.items() if v[0]>=150))
out["weakest_poets"]=pl[-5:];out["strongest_poets"]=pl[:5]
eras=defaultdict(list)
for r in rows: eras[r["era"]].append(r)
out["era"]={}
for e,R in sorted(eras.items()):
    if len(R)<150: continue
    f=[r for r in R if r["fw"]];c=[r for r in R if not r["fw"]]
    if len(f)<30: continue
    out["era"][e]={"n":len(R),"weak_frac":len(f)/len(R),"s2_fw":st.mean(r["s2"] for r in f),"s2_cw":st.mean(r["s2"] for r in c)}
# top weak words
tw=sorted(((len(v),w,st.mean(v)) for w,v in cnt.items()),reverse=True)[:12]
out["top_weak_words"]=tw
# bootstrap CI for fw-cw s2 diff
import random;random.seed(0)
bd=[]
for _ in range(500):
    a=[random.choice(F)["s2"] for _ in range(len(F))];b=[random.choice(C)["s2"] for _ in range(len(C))]
    bd.append(st.mean(a)-st.mean(b))
bd.sort();out["diff_fw_cw"]=st.mean(r["s2"] for r in F)-st.mean(r["s2"] for r in C);out["ci"]=(bd[12],bd[487])
print(json.dumps(out,indent=1,default=str))
json.dump(out,open("results/weak_line_endings_s2.json","w"),indent=1,default=str)
