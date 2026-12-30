"""Sensory-modality + sea/music/food/sleep vocabulary: entropy x line-final matched S2."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
G={"sight (see,saw,seen,look,looked,gaze,behold,beheld)":"see saw seen look looked gaze behold beheld watch watched".split(),
   "hearing (hear,heard,listen,sound,sounds,song,sing,sang,sung,voice)":"hear heard listen listened sound sounds song songs sing sang sung voice voices".split(),
   "touch (touch,touched,feel,felt,hand,hands,hold,held)":"touch touched feel felt hand hands hold held".split(),
   "taste/smell (taste,smell,scent,sweet,bitter,fragrant,perfume)":"taste tasted smell smelled scent scents sweet bitter fragrance perfume".split(),
   "sea/ship":"sea seas ocean wave waves ship ships sail sailed shore tide sailor harbor".split(),
   "music":"music lute harp pipe pipes lyre melody chord tune bells bell".split(),
   "food/drink":"bread wine water milk honey salt fruit apple apples drink drank eat ate feast".split(),
   "sleep/night":"sleep slept asleep sleeping night nights bed pillow".split()}
clean=lambda t:t.strip().lower().strip(".,;:!?\"'()—-")
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t["token"].strip()=="" or t.get("p_newline",0)>=0.9: continue
        nxt=T[i+1]["token"] if i+1<len(T) else "\n"
        fin=("\n" in nxt) or i+1==len(T)
        rows.append((t["entropy"],t["s2"],clean(t["token"]),fin))
bins=defaultdict(list)
for h,s,w,f in rows: bins[(int(h),f)].append(s)
bm={k:st.mean(v) for k,v in bins.items() if len(v)>=5}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={}
print("| group | n | matched S2 | 95% CI |\n|---|---|---|---|")
for g,ws in G.items():
    sel=[r for r in rows if r[2] in ws]
    d=[s-bm[(int(h),f)] for h,s,w,f in sel if (int(h),f) in bm]
    lo,hi=ci(d); out[g]={"n":len(d),"mean":st.mean(d),"lo":lo,"hi":hi}
    print(f"| {g} | {len(d)} | {st.mean(d):+.2f} | [{lo:+.2f}, {hi:+.2f}] |")
    per=defaultdict(list)
    for h,s,w,f in sel:
        if (int(h),f) in bm: per[w].append(s-bm[(int(h),f)])
    out[g]["words"]={w:(len(v),st.mean(v)) for w,v in per.items() if len(v)>=8}
json.dump(out,open("results/sensory_sea_music_vocab_s2.json","w"),indent=1)
for g,o in out.items(): print(g, {w:f"{m:+.2f}(n{n})" for w,(n,m) in sorted(o["words"].items(),key=lambda x:-x[1][1])})
