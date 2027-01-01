import json,pickle,re,collections,sys
from tkparse import norm,DIA
from emit_ti import TI
A='/home/claude/work/orig/'; O='/home/claude/work/out/'
d=json.load(open(A+'hadith_sharh.json'))
def bg(t):
    w=[x for x in norm(t).split() if x not in('قال','صلي','الله','عليه','وسلم','رسول','النبي')]; return [' '.join(w[i:i+2]) for i in range(len(w)-1)]
T={}
import gzip
for b in TI:
    p=O+('assets/book_%s.json'%b if b in('riyad','nawawi40') else 'books/%s.json'%b); T[b]={h['idInBook']:h['arabic'] for h in json.load(open(p))['hadiths']}
ENT=[(i,set(bg(e['title']))) for i,e in enumerate(d['entries'])]
M={};st=collections.Counter(); oldok=oldbad=0
for b,t in T.items():
    ix=collections.defaultdict(set); S={}
    for n,x in t.items():
        S[n]=set(bg(x))
        for k in S[n]: ix[k].add(n)
    best={}
    for i,s in ENT:
        if len(s)<4: continue
        c=collections.Counter()
        for k in s:
            for n in ix.get(k,()): c[n]+=1
        for n,v in c.items():
            r=v/len(s)
            if r>=.85 and (len(s)>=6 or r==1):
                # coverage of the matn itself: the explanation must be of this hadith, not of a phrase in a long one
                q=(r*len(s)/ (len(S[n])+6))
                if n not in best or (q,r)>best[n][:2]: best[n]=(q,r,i)
    M[b]={n:z[2] for n,z in best.items() if z[0]>=.28 }
    if b in d['map']:
        ok=bad=0
        for n,i in d['map'][b].items():
            n=int(n)
            if n not in S: bad+=1; continue
            s=dict(ENT)[i] if False else ENT[i][1]; r=len(s&S[n])/max(1,len(s))
            if r>=.6: ok+=1
            else: bad+=1
        print(b,'old map ok',ok,'bad',bad)
    print(b,'new',len(M[b]))
used=sorted({i for m in M.values() for i in m.values()}); re_={i:k for k,i in enumerate(used)}
out={'source':'موسوعة الأحاديث النبوية (hadeethenc.com)','entries':[{k:e[k] for k in('title','explanation','hints','grade','attribution') if e.get(k)} for e in (d['entries'][i] for i in used)],'map':{b:{str(n):re_[i] for n,i in sorted(m.items())} for b,m in M.items() if m}}
json.dump(out,open(O+'assets/enc_sharh.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
# Nawawi's Forty: by number, checked against the matn
s=json.load(open(O+'assets/sharh_nawawi40.json')); E={e['num']:e for e in s['entries']}; bad=[]
for i,e in enumerate(d['nawawi']):
    n=i+1; a=set(bg(T['nawawi40'][n])); m=set(bg(e['matn'])); r=len(a&m)/max(1,min(len(a),len(m)))
    if r<.5: bad.append((n,round(r,2)))
    else: E.setdefault(n,{'num':n})['sharh']=e['sharh']
print('nawawi bad',bad); s['source']='شرح الأربعين النووية، المنسوب إلى الإمام النووي'; s['entries']=[{k:E[n][k] for k in('num','sharh','g') if k in E[n]} for n in sorted(E)]
json.dump(s,open(O+'assets/sharh_nawawi40.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
import random; random.seed(5)
for b in ('muslim','nasai','darimi'):
    for n in random.sample(sorted(M[b]),3): print(b,n,DIA.sub('',T[b][n])[-130:],'||',d['entries'][M[b][n]]['title'][:110])
