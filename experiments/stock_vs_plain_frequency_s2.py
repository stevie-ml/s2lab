"""Stock-vs-plain: does a word's in-corpus frequency (poetry-stockness) predict its matched S2 premium?
Matched S2 = S2 minus mean S2 of same (entropy bin x line-final) cell. Word-level Spearman + frequency-tercile table,
plus a 'poetic-stock' list test (words GPT-2 itself predicts as alternatives often)."""
import json, statistics as st, random
from collections import defaultdict, Counter
random.seed(0)
data=json.load(open("results/corpus_results.json"))
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
alt=Counter()
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        w=clean(t["token"])
        if not w.isalpha(): continue
        rows.append((t["entropy"],t["s2"],w,("\n" in nxt) or i+1==len(T)))
        for a in (t.get("alternatives") or [])[:5]: alt[clean(a["token"])]+=1
bins=defaultdict(list)
for h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
per=defaultdict(list)
for h,s,w,f in rows:
    if (int(h),f) in bm: per[w].append(s-bm[(int(h),f)])
freq={w:len(v) for w,v in per.items()}
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
def spear(a,b):
    ra,rb=rank(a),rank(b); ma,mb=st.mean(ra),st.mean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/(sum((x-ma)**2 for x in ra)**.5*sum((y-mb)**2 for y in rb)**.5)
W=[w for w in per if freq[w]>=5]
rho=spear([freq[w] for w in W],[st.mean(per[w]) for w in W])
print("word types n>=5:",len(W),"rho(freq,mean premium)=%.3f"%rho)
# token-level tercile by word frequency
ws=sorted(W,key=lambda w:freq[w]); k=len(ws)//3
out={"n_types":len(W),"rho_freq_premium":rho,"terciles":{}}
for name,grp in (("rare",ws[:k]),("mid",ws[k:2*k]),("common",ws[2*k:])):
    d=[x for w in grp for x in per[w]]
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(500))
    out["terciles"][name]={"types":len(grp),"tokens":len(d),"min_f":freq[grp[0]],"max_f":freq[grp[-1]],"mean":st.mean(d),"ci":[m[12],m[487]]}
    print(name,out["terciles"][name])
# stock = frequently in GPT-2 top-5 alternatives (model expects it) among words n>=8
W8=[w for w in W if freq[w]>=8]
ar=[alt[w]/freq[w] for w in W8]
rho2=spear(ar,[st.mean(per[w]) for w in W8])
print("rho(altrate,premium) n=%d: %.3f"%(len(W8),rho2)); out["rho_altrate_premium"]=rho2
srt=sorted(W8,key=lambda w:alt[w]/freq[w]); k=len(srt)//3
for name,grp in (("rarely_expected",srt[:k]),("often_expected",srt[-k:])):
    d=[x for w in grp for x in per[w]]
    out[name]={"types":len(grp),"mean":st.mean(d),"examples":grp[-8:] if name=="often_expected" else grp[:8]}
    print(name,len(grp),"%.2f"%st.mean(d),out[name]["examples"])
json.dump(out,open("results/stock_vs_plain_frequency_s2.json","w"),indent=1)
