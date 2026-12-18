"""Comparatives/superlatives vs S2. Word-level (merge subword tokens), lexical heuristics, no tagger.
Classes: degree adverbs (more/most/less/least), -er/-est forms from a whitelist of common adjectives,
irregulars (better/best/worse/worst), vs matched baseline of all other whole words."""
import json,re,statistics as st,math
from collections import defaultdict
D=json.load(open('results/corpus_results.json'))
base=['dark','deep','old','young','high','low','long','short','sweet','bright','cold','warm','strong','weak','near','far','slow','fair','dear','soft','loud','wild','pale','sad','proud','small','great','late','wide','black','green','white','blue','red','kind','wise','rich','poor','sharp','thick','thin','clear','light','gray','grey','lone','hard','few','full','free','still','swift','fierce']
cmp_={b+'er' for b in base}|{b+'r' for b in base if b.endswith('e')}|{'greater','later','wider','fairer','sadder','paler'}
sup={b+'est' for b in base}|{b+'st' for b in base if b.endswith('e')}|{'greatest','latest','widest','fairest'}
irr_c={'better','worse','further','farther','elder'};irr_s={'best','worst','furthest','farthest','eldest'}
adv_c={'more','less'};adv_s={'most','least'}
def cls(w):
    if w in cmp_|irr_c: return 'comparative'
    if w in sup|irr_s: return 'superlative'
    if w in adv_c: return 'more/less'
    if w in adv_s: return 'most/least'
    return None
acc=defaultdict(list);nxt=defaultdict(list)
for p in D:
    ws=[];cur=None
    for t in p['tokens']:
        tok=t['token']
        if tok.startswith(' ') or cur is None:
            if cur: ws.append(cur)
            cur=[tok.strip().lower(),t['s2'],t['surprisal']]
        else:
            cur[0]+=tok.strip().lower();cur[1]+=t['s2'];cur[2]+=t['surprisal']
    if cur: ws.append(cur)
    for i,(w,s,su) in enumerate(ws):
        w=re.sub(r'[^a-z]','',w)
        if not w: continue
        c=cls(w) or 'other'
        acc[c].append(s)
        if c!='other' and i+1<len(ws): nxt[c].append(ws[i+1][1])
        elif c=='other': nxt['other'].append(ws[i+1][1]) if i+1<len(ws) else None
out={}
mo=st.mean(acc['other']);so=st.pstdev(acc['other'])
for c,v in acc.items():
    se=so/math.sqrt(len(v))
    out[c]=dict(n=len(v),mean_s2=st.mean(v),median=st.median(v),z_vs_other=(st.mean(v)-mo)/se,next_word_s2=st.mean(nxt[c]) if nxt[c] else None)
json.dump(out,open('results/comparative_superlative_s2.json','w'),indent=1)
for c,v in out.items(): print(c,{k:(round(x,3) if isinstance(x,float) else x) for k,x in v.items()})
