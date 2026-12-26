"""
'to': infinitive marker vs preposition. Classify by NEXT word (the/a/his/her/my/... / proper-ish => preposition;
base-verb-like => infinitive) using next-token S2 only for the neighbour, and a simple heuristic: next word in a
determiner/pronoun list => preposition; next word in a common base-verb list => infinitive.
Reports form-S2 premium (entropy-matched, integer bins), next-token premium, poet sign counts, bootstrap CI.
Form S2 of 'to' cannot depend on its own continuation, so differences reflect context preceding it
(prev word class: verb of wanting/going/modal-ish vs noun/motion).
"""
import json, statistics as st, random
from collections import defaultdict
random.seed(0)
data=json.load(open("results/corpus_results.json"))
def ok(t): return t.get("p_newline",0)<0.9
allt=[];recs=[]
for p in data:
    toks=[t for t in p["tokens"] if ok(t)];a=p["metadata"]["author"]
    for t in toks: allt.append((t["entropy"],t["s2"]))
    for i in range(1,len(toks)-1):
        t=toks[i]
        if t["token"]==" to":
            n=toks[i+1]
            if not(n["token"].startswith(" ") and n["token"].strip().isalpha()): continue
            recs.append(dict(prev=toks[i-1]["token"].strip().lower(),nxt=n["token"].strip().lower(),h=t["entropy"],s=t["s2"],nh=n["entropy"],ns=n["s2"],a=a))
bins=defaultdict(list)
for h,s in allt: bins[int(h)].append(s)
bm={k:st.mean(v) for k,v in bins.items()}
DET={"the","a","an","his","her","my","your","our","their","its","this","that","these","those","me","him","us","them","thee","you","each","every","all","some","no","one","any"}
VERB={"be","have","see","go","know","make","take","get","find","say","do","come","give","hear","feel","live","die","sleep","love","speak","tell","think","keep","let","bear","hold","stand","sing","fall","rise","look","walk","run","turn","leave","stay","wake","cry","weep","dream","read","write","fly","burn","grow","rest","pass","wait","call","bring","show","try","lie","drink","eat","meet","win","lose","break","tear","build","play","pray","remember","forget","begin","cease","kiss","touch","hide","seek","fear","hope","wish","dance","laugh","smile","move","reach","carry","free","end","stop","tell","ask","answer","fill","change","become","own","hang","drive","ride","sail"}
def prem(rs,k):
    return [(r["ns"]-bm[int(r["nh"])]) if k=="n" else (r["s"]-bm[int(r["h"])]) for r in rs]
def boot(d,n=1000):
    x=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(n));return x[25],x[975]
out=[]
def row(label,rs):
    if len(rs)<10: return
    f=prem(rs,"f");n=prem(rs,"n");fl,fh=boot(f);nl,nh=boot(n)
    b=defaultdict(list)
    for r,v in zip(rs,n): b[r["a"]].append(v)
    pp=sum(st.mean(v)>0 for v in b.values())
    print(f"{label:38s} n={len(rs):4d} rawS2form={st.mean(r['s'] for r in rs):+.2f} form={st.mean(f):+.2f}[{fl:+.2f},{fh:+.2f}] next={st.mean(n):+.2f}[{nl:+.2f},{nh:+.2f}] poets+ {pp}/{len(b)}")
    out.append(dict(label=label,n=len(rs),form=st.mean(f),form_ci=[fl,fh],nxt=st.mean(n),nxt_ci=[nl,nh],poets_pos=pp,poets=len(b)))
row("to (all, word-next)",recs)
row("to + determiner/pronoun (prepositional)",[r for r in recs if r["nxt"] in DET])
row("to + base verb list (infinitival)",[r for r in recs if r["nxt"] in VERB])
row("to + other",[r for r in recs if r["nxt"] not in DET and r["nxt"] not in VERB])
print("by previous word")
for pv in ["want","wanted","going","go","went","came","come","back","from","up","down","close","nearer","able","used","said","not","how","what","and","way","time","who"]:
    row(f"  prev={pv}",[r for r in recs if r["prev"]==pv])
print("prev group")
MOT={"go","went","going","came","come","back","up","down","close","nearer","near","run","ran","walk","walked","turn","turned","return","returned","fly","flew"}
WANT={"want","wanted","wish","wished","hope","hoped","try","tried","begin","began","love","loved","long","longed","need","needed","seem","seemed","able","ought","used","have","had","has"}
row("  prev=motion/direction",[r for r in recs if r["prev"] in MOT])
row("  prev=desire/aspect",[r for r in recs if r["prev"] in WANT])
row("  prev=noun-ish (other)",[r for r in recs if r["prev"] not in MOT|WANT])
print("infinitive split: next-token premium among most-frequent verbs")
row("  to be",[r for r in recs if r["nxt"]=="be"])
row("  to see/hear/feel (perception)",[r for r in recs if r["nxt"] in("see","hear","feel","look","touch")])
row("  to die/sleep/rest/fall (mortality)",[r for r in recs if r["nxt"] in("die","sleep","rest","fall","end","cease","burn")])
json.dump(out,open("results/to_infinitive_vs_preposition_s2.json","w"),indent=1)
