"""
Determiner choice and the noun it licenses: does the kind of determiner (the / a / possessive / demonstrative / quantifier)
change S2 of the determiner itself and of the following word? Is the DET->next-word cost shifted by definiteness?
Next word = alphabetic, space-initial, no newline between. Compare era groups and bootstrap CI for key contrasts.
"""
import json, re, random, numpy as np, collections
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
CL={'definite':{'the'},'indefinite':{'a','an'},'possessive':{'my','thy','thine','his','her','our','your','their','its','mine'},
    'demonstrative':{'this','that','these','those','yon'},'quantifier':{'some','every','each','all','no','any','many','one'}}
inv={w:k for k,v in CL.items() for w in v}
det=collections.defaultdict(list); nxt=collections.defaultdict(list); nxt_ent=collections.defaultdict(list)
byera=collections.defaultdict(lambda:collections.defaultdict(list)); bw=collections.defaultdict(list)
for p in d:
    T=p['tokens']; era=p['metadata']['era']
    for i,t in enumerate(T[:-1]):
        tok=t['token']
        if not tok.startswith(' ') or '\n' in tok: continue
        w=tok.strip().lower()
        if w not in inv: continue
        n=T[i+1]
        if '\n' in n['token'] or not re.fullmatch(r" [A-Za-z]+",n['token']) or t.get('p_newline',0)>=0.9: continue
        c=inv[w]; det[c].append(t['s2']); nxt[c].append(n['s2']); nxt_ent[c].append(n['entropy'])
        byera[c][era].append(n['s2']); bw[w].append(n['s2'])
m=lambda x:round(float(np.mean(x)),3)
res={'classes':{c:{'n':len(det[c]),'det_s2':m(det[c]),'next_s2':m(nxt[c]),'next_entropy':m(nxt_ent[c]),'next_s2_gt2':m([x>2 for x in nxt[c]])} for c in CL if det[c]}}
random.seed(0)
def diff(a,b):
    bs=sorted(np.mean(random.choices(a,k=len(a)))-np.mean(random.choices(b,k=len(b))) for _ in range(1000)); return [round(float(np.mean(a)-np.mean(b)),3),round(bs[25],3),round(bs[975],3)]
res['contrasts_next_s2']={'definite-indefinite':diff(nxt['definite'],nxt['indefinite']),'possessive-definite':diff(nxt['possessive'],nxt['definite']),'demonstrative-definite':diff(nxt['demonstrative'],nxt['definite'])}
res['by_era_next_s2']={c:{e:[len(v),m(v)] for e,v in byera[c].items() if len(v)>=30} for c in byera}
res['by_word_next_s2']={w:[len(v),m(v)] for w,v in sorted(bw.items(),key=lambda x:-len(x[1])) if len(v)>=30}
json.dump(res,open('results/determiner_noun_s2.json','w'),indent=1); print(json.dumps(res,indent=1))
