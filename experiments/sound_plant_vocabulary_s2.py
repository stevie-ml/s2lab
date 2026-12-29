"""Sound/silence vs plant/flora vocabulary: entropy-matched S2 premium per category and per word."""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
LEX={
 "silence":"silence silent silently hush hushed still stillness quiet quietly mute dumb soundless".split(),
 "voice_speech":"voice voices whisper whispers whispered whispering cry cried cries scream shout word words speak spoke tongue".split(),
 "music":"song songs sing sings sang singing music tune melody chant hymn lyre harp bell bells drum".split(),
 "noise":"noise sound sounds echo echoes thunder roar roared ring rang hum humming rustle murmur".split(),
 "tree":"tree trees oak elm pine bough boughs branch branches leaf leaves root roots forest wood woods bark".split(),
 "flower":"flower flowers rose roses lily violet petal petals bloom blooms blossom blossoms bud garden grass".split(),
}
w2c={w:c for c,ws in LEX.items() for w in ws}
rows=[]
for p in data:
    T=p["tokens"]
    for i,t in enumerate(T):
        if t.get("p_newline",0)>=0.9 or t["token"].strip()=="": continue
        w=t["token"].strip().lower()
        nxt=T[i+1]["token"] if i+1<len(T) else " "
        if t["token"].startswith(" ") or i==0 or T[i-1]["token"].endswith("\n") or True:
            rows.append((t["entropy"],t["s2"],w2c.get(w) if nxt.startswith((" ","\n",",",".",";",":","!","?")) or not nxt[:1].isalpha() else None,w))
bins=defaultdict(list)
for h,s,_,_ in rows: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
def ci(d,n=1000):
    m=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n)); return m[25],m[975]
out={"N":len(rows),"mean_s2":st.mean(r[1] for r in rows),"cats":{},"words":{}}
print("N",out["N"])
for c in LEX:
    rs=[r for r in rows if r[2]==c]; d=[s-bm[int(h)] for h,s,_,_ in rs]; lo,hi=ci(d)
    out["cats"][c]=dict(n=len(rs),s2=st.mean(r[1] for r in rs),H=st.mean(r[0] for r in rs),matched=st.mean(d),lo=lo,hi=hi)
    print(c,{k:round(v,2) for k,v in out["cats"][c].items()})
byw=defaultdict(list)
for h,s,c,w in rows:
    if c: byw[w].append(s-bm[int(h)])
for w,d in sorted(byw.items(),key=lambda x:-st.mean(x[1])):
    if len(d)>=8: out["words"][w]=dict(cat=w2c[w],n=len(d),matched=st.mean(d))
for w,v in out["words"].items(): print(w,v["cat"],v["n"],round(v["matched"],2))
json.dump(out,open("results/sound_plant_vocabulary_s2.json","w"),indent=1)
