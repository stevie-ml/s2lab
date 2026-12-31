"""External-prior test: does a word's GPT-2 unconditional prior (log p(' word'|<|endoftext|>), full multi-subword
probability) predict matched S2 premium, breaking the alt-rate circularity of stock_vs_plain_frequency_s2?"""
import json, statistics as st, random, torch
from collections import defaultdict
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
random.seed(0)
data=json.load(open("results/corpus_results.json"))
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        w=clean(t["token"])
        if not w.isalpha(): continue
        rows.append((t["entropy"],t["s2"],w,("\n" in nxt) or i+1==len(T)))
bins=defaultdict(list)
for h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
per=defaultdict(list)
for h,s,w,f in rows:
    if (int(h),f) in bm: per[w].append(s-bm[(int(h),f)])
W=[w for w in per if len(per[w])>=5]
tok=GPT2TokenizerFast.from_pretrained("gpt2"); m=GPT2LMHeadModel.from_pretrained("gpt2").eval()
def prior(w):
    ids=tok.encode(" "+w); x=torch.tensor([[tok.eos_token_id]+ids])
    with torch.no_grad(): lp=torch.log_softmax(m(x).logits[0],-1)
    return sum(lp[j,ids[j]].item() for j in range(len(ids)))/0.6931
pr={w:prior(w) for w in W}
fr={w:len(per[w]) for w in W}
mp={w:st.mean(per[w]) for w in W}
def rank(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x)
    for k,i in enumerate(o): r[i]=k
    return r
def spear(a,b):
    ra,rb=rank(a),rank(b); ma,mb=st.mean(ra),st.mean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/(sum((x-ma)**2 for x in ra)**.5*sum((y-mb)**2 for y in rb)**.5)
A=[pr[w] for w in W];B=[mp[w] for w in W];C=[fr[w] for w in W]
r_pb,r_pc,r_cb=spear(A,B),spear(A,C),spear(C,B)
partial=(r_pb-r_pc*r_cb)/(((1-r_pc**2)*(1-r_cb**2))**.5)
print("types",len(W),"rho(prior,premium)=%.3f rho(prior,corpusfreq)=%.3f rho(freq,premium)=%.3f partial(prior|freq)=%.3f"%(r_pb,r_pc,r_cb,partial))
# bootstrap CI of rho over types
bs=sorted(spear(*zip(*[(A[i],B[i]) for i in (random.randrange(len(W)) for _ in W)])) for _ in range(300))
print("CI",bs[7],bs[292])
ws=sorted(W,key=lambda w:pr[w]); k=len(ws)//3
out={"n_types":len(W),"rho_prior_premium":r_pb,"rho_prior_freq":r_pc,"rho_freq_premium":r_cb,"partial_prior_given_freq":partial,"ci":[bs[7],bs[292]],"terciles":{}}
for name,g in (("low_prior(unexpected-out-of-context)",ws[:k]),("mid",ws[k:2*k]),("high_prior",ws[2*k:])):
    d=[x for w in g for x in per[w]]
    out["terciles"][name]={"types":len(g),"tokens":len(d),"mean":st.mean(d),"examples":g[:6] if name.startswith("low") else g[-8:] if name=="high_prior" else []}
    print(name,len(g),len(d),"%.2f"%st.mean(d),out["terciles"][name]["examples"])
# within same corpus-frequency tercile
fs=sorted(W,key=lambda w:fr[w]); k=len(fs)//3
out["within_freq_tercile"]={}
for name,g in (("rare",fs[:k]),("mid",fs[k:2*k]),("common",fs[2*k:])):
    gs=sorted(g,key=lambda w:pr[w]); h=len(gs)//2
    lo=[x for w in gs[:h] for x in per[w]]; hi=[x for w in gs[h:] for x in per[w]]
    out["within_freq_tercile"][name]={"low_prior":st.mean(lo),"high_prior":st.mean(hi)}
    print(name,"low prior %.2f high prior %.2f"%(st.mean(lo),st.mean(hi)))
json.dump(out,open("results/external_prior_premium_s2.json","w"),indent=1)
