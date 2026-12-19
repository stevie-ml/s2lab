"""
Poetic elision & apostrophe forms (o'er, 'tis, heav'n, lov'd, walkin') vs standard contractions
(don't, I'm, possessive 's). Words reassembled from BPE pieces; word S2 = sum of token S2 over pieces
(total surprisal minus total entropy over the word). Filters p_newline>=0.9 positions.
Question: does the poet's marked orthography cost the model more than plain contractions, and is the
cost paid at the apostrophe piece or the word's first piece? Does it vary by era?
"""
import json, re, statistics as st, collections, random
import numpy as np
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
APOS="['\u2019]"
def cat(w):
    lw=w.lower()
    if re.fullmatch(r"(o'er|e'er|ne'er|e'en|ev'ry|ev'ning|heav'n|howe'er|whate'er|whene'er|wher'e?er|o'ershadow\w*|o'erflow\w*)",lw) or re.match(r"(o'er|e'er|ne'er|heav'n|ev'r|ov'r)",lw): return 'poetic_elision'
    if re.match(r"'(tis|twas|twere|twill|twould|neath|gainst|mid|midst|bove|fore|round|till|cause)$",lw): return 'leading_elision'
    if re.fullmatch(r"\w+[a-z]'d",lw) and not re.fullmatch(r"(i|you|he|she|we|they|it|who|that|there)'d",lw): return 'ed_apostrophe'
    if re.fullmatch(r"\w+in'",lw): return 'dropped_g'
    if re.search(r"n't$",lw) or re.fullmatch(r"\w+'(ll|m|re|ve|d)",lw): return 'std_contraction'
    if re.fullmatch(r"\w+'s",lw): return 'possessive_or_is'
    if re.fullmatch(r"\w+s'",lw): return 'plural_possessive'
    return None
rows=collections.defaultdict(list); era=collections.defaultdict(lambda: collections.defaultdict(list))
ctrl=[]; ex=collections.defaultdict(collections.Counter)
for p in d:
    T=p['tokens']; i=0; n=len(T)
    while i<n:
        t=T[i]
        if '\n' in t['token'] or t.get('p_newline',0)>=0.9: i+=1; continue
        # word start
        if not (t['token'].startswith(' ') or i==0 or '\n' in T[i-1]['token']): i+=1; continue
        j=i+1
        while j<n and not T[j]['token'].startswith((' ','\n')) and '\n' not in T[j]['token'] and re.match(r"^[A-Za-z'\u2019]",T[j]['token']): j+=1
        pieces=T[i:j]; w=''.join(x['token'] for x in pieces).strip()
        w=re.sub(r"[\u2019]","'",w); w2=re.sub(r"^[^A-Za-z']+|[^A-Za-z']+$","",w)
        c=cat(w2) if "'" in w2 else None
        if any(x.get('p_newline',0)>=0.9 for x in pieces): i=j; continue
        s2=sum(x['s2'] for x in pieces); su=sum(x['surprisal'] for x in pieces)
        if c:
            rows[c].append((s2,su,len(pieces),p['metadata']['era'])); era[c][p['metadata']['era']].append(s2); ex[c][w2.lower()]+=1
        elif re.fullmatch(r"[A-Za-z]+",w2) and len(pieces)>=1: ctrl.append((s2,su,len(pieces)))
        i=j
m=lambda x: round(float(np.mean(x)),3)
res={'control_plain_words':{'n':len(ctrl),'s2':m([c[0] for c in ctrl]),'surprisal':m([c[1] for c in ctrl]),'pieces':m([c[2] for c in ctrl])}}
random.seed(0)
for c,v in rows.items():
    s=[x[0] for x in v]
    b=sorted(np.mean(random.choices(s,k=len(s))) for _ in range(1000))
    res[c]={'n':len(v),'s2':m(s),'ci95':[round(b[25],3),round(b[975],3)],'surprisal':m([x[1] for x in v]),'pieces':m([x[2] for x in v]),
            'top':ex[c].most_common(6),'by_era':{e:(m(a),len(a)) for e,a in sorted(era[c].items()) if len(a)>=8}}
json.dump(res,open('results/elision_apostrophe_s2.json','w'),indent=1)
print(json.dumps(res,indent=1))
