"""Control for look'd-style spellings: compare S2 of -'d words with regular -ed words (same word-level method)
and with the same stems spelled -ed elsewhere in corpus; also apostrophe-piece vs first-piece decomposition."""
import json,re,numpy as np
d=json.load(open('results/corpus_results.json'))
d=[p for p in d if p['metadata'].get('language','en')=='en' and p['metadata'].get('era')!='control']
ap=[];reg=[];first=[];apos=[];rest=[];pair=[]
stems={}
words=[]
for p in d:
    T=p['tokens'];i=0;n=len(T)
    while i<n:
        t=T[i]
        if '\n' in t['token'] or t.get('p_newline',0)>=0.9 or not(t['token'].startswith(' ') or i==0 or '\n' in T[i-1]['token']): i+=1;continue
        j=i+1
        while j<n and not T[j]['token'].startswith((' ','\n')) and re.match(r"^[A-Za-z'\u2019]",T[j]['token']): j+=1
        pcs=T[i:j];w=re.sub(r"^[^A-Za-z']+|[^A-Za-z']+$","",''.join(x['token'] for x in pcs).strip().replace('\u2019',"'")).lower()
        if any(x.get('p_newline',0)>=0.9 for x in pcs): i=j;continue
        s2=sum(x['s2'] for x in pcs); words.append((w,s2,pcs)); i=j
for w,s2,pcs in words:
    if re.fullmatch(r"[a-z]{3,}[a-z]'d",w) and not re.fullmatch(r"(i|you|he|she|we|they|it|who|that|there)'d",w):
        ap.append(s2); first.append(pcs[0]['s2']); rest.append(sum(x['s2'] for x in pcs[1:]))
    elif re.fullmatch(r"[a-z]{3,}ed",w): reg.append(s2); stems.setdefault(w[:-2],[]).append(s2)
m=lambda x:round(float(np.mean(x)),3)
# paired: stem of look'd -> looked
for w,s2,pcs in words:
    if re.fullmatch(r"[a-z]{3,}[a-z]'d",w):
        st=w[:-2]
        for k in (st,st+'e'):
            if k in stems: pair.append((s2,np.mean(stems[k])));break
print('ap n',len(ap),'S2',m(ap),'first-piece',m(first),'rest',m(rest))
print('regular -ed n',len(reg),'S2',m(reg))
print('paired n',len(pair),'apos',m([a for a,b in pair]),'regular same stem',m([b for a,b in pair]))
json.dump({'ap_n':len(ap),'ap_s2':m(ap),'first_piece':m(first),'rest':m(rest),'reg_n':len(reg),'reg_s2':m(reg),'pair_n':len(pair),'pair_apos':m([a for a,b in pair]) if pair else None,'pair_reg':m([b for a,b in pair]) if pair else None},open('results/elision_ed_control.json','w'),indent=1)
