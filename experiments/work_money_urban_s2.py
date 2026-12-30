"""Work / money / urban vocabulary: entropy+line-final matched S2 premium with bootstrap CI."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
GROUPS={
 "money/commerce":"money gold silver coin coins pay paid price cost buy sold sell wealth rich poor poverty debt".split(),
 "work/labor":"work worked working labor labour toil toiled job wage wages hands hammer plough plow factory mill".split(),
 "city/street":"city cities street streets town towns road roads window windows door doors room rooms house".split(),
 "machine/modern":"machine machines engine train trains car cars radio phone wire wires electric steel iron concrete".split(),
 "country/field":"field fields meadow meadows farm barn hill hills valley woods wood forest grove".split(),
}
rows=[]
for p in data:
    if p['metadata'].get('language','en')!='en': continue
    prev=None
    for t in p["tokens"]:
        if t.get("p_newline",0)>=0.9 or not t["token"].strip(): continue
        rows.append((t["entropy"],t["s2"],t["token"].strip().lower().strip(".,;:!?\"'()—-"),t.get("p_newline",0)>0.3,p['metadata']['era']))
cell=defaultdict(list)
for h,s,w,lf,e in rows: cell[(int(h),lf)].append(s)
cm={k:st.mean(v) for k,v in cell.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
for g,ws in GROUPS.items():
    d=[s-cm[(int(h),lf)] for h,s,w,lf,e in rows if w in ws]
    lo,hi=ci(d); out[g]=dict(n=len(d),matched=st.mean(d),ci=[lo,hi],words={})
    for w in ws:
        dd=[s-cm[(int(h),lf)] for h,s,x,lf,e in rows if x==w]
        if len(dd)>=8: out[g]["words"][w]=(len(dd),round(st.mean(dd),2))
    eras={}
    for e in sorted({r[4] for r in rows}):
        dd=[s-cm[(int(h),lf)] for h,s,w,lf,ee in rows if w in ws and ee==e]
        if len(dd)>=15: eras[e]=(len(dd),round(st.mean(dd),2))
    out[g]["eras"]=eras
    print(f"{g:15s} n={len(d):4d} {st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]\n  {out[g]['words']}\n  {eras}")
json.dump(out,open("results/work_money_urban_s2.json","w"),indent=1)
# robustness: drop most extreme words
for g,drop in [("money/commerce",["rich","poor"]),("machine/modern",["car"])]:
    d=[s-cm[(int(h),lf)] for h,s,w,lf,e in rows if w in GROUPS[g] and w not in drop]
    lo,hi=ci(d); out[g]["without_"+"_".join(drop)]=dict(n=len(d),matched=st.mean(d),ci=[lo,hi])
    print(f"{g} without {drop}: n={len(d)} {st.mean(d):+.2f} [{lo:+.2f},{hi:+.2f}]")
json.dump(out,open("results/work_money_urban_s2.json","w"),indent=1)
