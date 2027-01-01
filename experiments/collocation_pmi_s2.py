"""Collocation strength vs S2: for each adjacent word pair (w1,w2) inside a line, compute leave-one-poem-out corpus PMI
(add-1 smoothed). Does GPT-2 S2 on w2 fall with collocational strength? Is there a residual after controlling for unigram frequency?
Also: which poets/eras use the most novel (PMI<0 / unseen) pairs, and is S2 of novel pairs higher?"""
import json, math, re, statistics as st
from collections import Counter, defaultdict
data=json.load(open("results/corpus_results.json"))
def words(p):
    out=[]  # (word, s2, surprisal, entropy) for whole-word tokens preceded by space, same line
    prev=None
    for t in p["tokens"]:
        tok=t["token"]
        if tok=="\n": prev=None; continue
        w=tok.strip().lower()
        if not tok.startswith(" ") or not re.fullmatch(r"[a-z']+",w): prev=None if not re.fullmatch(r"[a-z']+",w) else prev; 
        if tok.startswith(" ") and re.fullmatch(r"[a-z']+",w):
            out.append((prev,w,t["s2"],t["surprisal"],t["entropy"],t["rank"])); prev=w
        else: prev=None
    return out
P=[(p,words(p)) for p in data]
uni=Counter(); bi=Counter(); N=0; B=0
per=[]
for p,ws in P:
    u=Counter(); b=Counter()
    for pv,w,*_ in ws:
        u[w]+=1
        if pv: b[(pv,w)]+=1
    per.append((u,b)); uni.update(u); bi.update(b)
N=sum(uni.values()); B=sum(bi.values()); V=len(uni)
rows=[]
for (p,ws),(u,b) in zip(P,per):
    for pv,w,s2,sur,ent,rk in ws:
        if not pv: continue
        cb=bi[(pv,w)]-b[(pv,w)]; c1=uni[pv]-u[pv]; c2=uni[w]-u[w]
        if c1<1 or c2<1: continue
        pmi=math.log2(((cb+0.5)/(B))/(((c1+0.5)/N)*((c2+0.5)/N)))
        rows.append(dict(a=p["metadata"]["author"],era=p["metadata"]["era"],pmi=pmi,seen=cb>0,lf=math.log10(c2+1),s2=s2,sur=sur,ent=ent,rk=rk))
print(len(rows))
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
def cor(a,b):
    ma,mb=st.mean(a),st.mean(b)
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sum((x-ma)**2 for x in a)**.5*sum((y-mb)**2 for y in b)**.5)
def sp(a,b): return cor(rank(a),rank(b))
def partial(x,y,z):
    rxy,rxz,ryz=sp(x,y),sp(x,z),sp(y,z)
    return (rxy-rxz*ryz)/(((1-rxz**2)*(1-ryz**2))**.5)
pm=[r["pmi"] for r in rows]; out={"n":len(rows)}
for k in ("s2","sur","ent"):
    out["rho_pmi_"+k]=sp(pm,[r[k] for r in rows]); print("rho(pmi,%s)=%.3f"%(k,out["rho_pmi_"+k]))
out["partial_pmi_s2_given_lf"]=partial(pm,[r["s2"] for r in rows],[r["lf"] for r in rows])
out["partial_pmi_s2_given_lf_ent"]=None
print("partial pmi~s2 | unigram freq = %.3f"%out["partial_pmi_s2_given_lf"])
out["partial_pmi_sur_given_lf"]=partial(pm,[r["sur"] for r in rows],[r["lf"] for r in rows]); print("partial pmi~surprisal | freq = %.3f"%out["partial_pmi_sur_given_lf"])
qs=sorted(pm); cuts=[qs[len(qs)*k//5] for k in (1,2,3,4)]
bins=defaultdict(list)
for r in rows: bins[sum(r["pmi"]>c for c in cuts)].append(r)
out["quintiles"]={}
for q in sorted(bins):
    R=bins[q]; out["quintiles"][q]=dict(n=len(R),pmi=st.mean(r["pmi"] for r in R),s2=st.mean(r["s2"] for r in R),sur=st.mean(r["sur"] for r in R),ent=st.mean(r["ent"] for r in R),top1=st.mean(r["rk"]==0 for r in R))
    print("Q%d"%q,{k:round(v,3) for k,v in out["quintiles"][q].items()})
uns=[r for r in rows if not r["seen"]]; sn=[r for r in rows if r["seen"]]
out["unseen"]=dict(n=len(uns),frac=len(uns)/len(rows),s2=st.mean(r["s2"] for r in uns),sur=st.mean(r["sur"] for r in uns))
out["seen"]=dict(n=len(sn),s2=st.mean(r["s2"] for r in sn),sur=st.mean(r["sur"] for r in sn))
print("unseen",out["unseen"],"seen",out["seen"])
# frequency-matched: within lf bins compare unseen vs seen
by=defaultdict(lambda:([],[]))
for r in rows: by[round(r["lf"]*2)/2][0 if not r["seen"] else 1].append(r["s2"])
d=[(st.mean(a)-st.mean(b),len(a)) for a,b in by.values() if len(a)>=30 and len(b)>=30]
out["matched_unseen_minus_seen_s2"]=sum(x*n for x,n in d)/sum(n for _,n in d); print("freq-matched unseen-seen S2 premium",out["matched_unseen_minus_seen_s2"])
pe=defaultdict(list)
for r in rows: pe[r["a"]].append(r)
pl=sorted((st.mean(not x["seen"] for x in v),a,len(v)) for a,v in pe.items() if len(v)>=300)
out["poet_novel_low"]=pl[:5]; out["poet_novel_high"]=pl[-5:]; print(pl[:5],pl[-5:])
ee=defaultdict(list)
for r in rows: ee[r["era"]].append(r)
out["era"]={e:dict(n=len(v),unseen=st.mean(not x["seen"] for x in v),mean_pmi=st.mean(x["pmi"] for x in v),s2=st.mean(x["s2"] for x in v)) for e,v in ee.items() if len(v)>=300}
for e,v in out["era"].items(): print(e,v)
json.dump(out,open("results/collocation_pmi_s2.json","w"),indent=1)
