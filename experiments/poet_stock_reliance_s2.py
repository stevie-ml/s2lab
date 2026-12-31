"""Per-poet stock reliance: fraction of a poet's content tokens that are 'stock' words, where stockness is
the leave-one-poet-out mean matched S2 premium of that word (computed from OTHER poets only) -> no self-circularity.
Then: does a poet's stock reliance predict their own mean matched S2?"""
import json, statistics as st
from collections import defaultdict
data=json.load(open("results/corpus_results.json"))
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
for p in data:
    T=p["tokens"]; a=p["metadata"]["author"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        w=clean(t["token"])
        if w.isalpha(): rows.append((a,t["entropy"],t["s2"],w,("\n" in nxt) or i+1==len(T)))
bins=defaultdict(list)
for a,h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
rows=[(a,w,s-bm[(int(h),f)]) for a,h,s,w,f in rows if (int(h),f) in bm]
tot=defaultdict(lambda:[0.0,0]); pa=defaultdict(lambda:defaultdict(lambda:[0.0,0]))
for a,w,m in rows:
    tot[w][0]+=m; tot[w][1]+=1; pa[a][w][0]+=m; pa[a][w][1]+=1
res={}
for a,ws in pa.items():
    n=sum(c for _,c in ws.values())
    if n<400: continue
    stock=0;known=0;own=0.0
    for w,(s,c) in ws.items():
        os_,oc=tot[w][0]-s,tot[w][1]-c
        own+=s
        if oc>=5:
            known+=c
            if os_/oc<0: stock+=c   # others find this word conformist
    res[a]={"tokens":n,"own_premium":own/n,"stock_share":stock/known if known else None,"coverage":known/n}
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
def sp(a,b):
    ra,rb=rank(a),rank(b);ma,mb=st.mean(ra),st.mean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/(sum((x-ma)**2 for x in ra)**.5*sum((y-mb)**2 for y in rb)**.5)
A=[a for a in res if res[a]["stock_share"] is not None]
rho=sp([res[a]["stock_share"] for a in A],[res[a]["own_premium"] for a in A])
print("poets",len(A),"rho(stock_share,own_premium)=%.3f"%rho)
for a in sorted(A,key=lambda a:res[a]["stock_share"]): print("%-28s n=%5d stock=%.3f prem=%+.2f"%(a[:28],res[a]["tokens"],res[a]["stock_share"],res[a]["own_premium"]))
json.dump({"rho":rho,"poets":res},open("results/poet_stock_reliance_s2.json","w"),indent=1)
