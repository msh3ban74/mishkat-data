import pickle,json,gzip,collections,re
from sharhbuild import *; import gharib as G; import isnad as IS
import sharhbuild
OUT,IDS=pickle.load(open('pack.pkl','rb')); X,res=pickle.load(open('xbooks.pkl','rb')); books=pickle.load(open('books.pkl','rb')); G.setdf(books); ix,_=G.index(None)
A='/home/claude/work/orig/'; st=collections.Counter()
SH={}
title,H,new,info=build('bulugh_almaram'); info.pop('_w',None); print(info); v=Voc('bulugh_almaram'); SH['bulugh_almaram']=(title,{k:v.apply(x)[0] for k,x in new.items()},new)
d=json.load(open(A+'sharh_riyad.json')); num=X['riyad']['old']; r={};bad=0
def s3(t):
    w=norm(t).split(); return {' '.join(w[i:i+2]) for i in range(len(w)-1)}
SK={n:s3(t) for n,t in X['riyad']['T'].items()}; iv=collections.defaultdict(set)
for n,k in SK.items():
    for x in k: iv[x].add(n)
badl=[];seen=collections.Counter()
for e in d['entries']:
    n=num.get(e['num']); 
    if n is None: bad+=1; continue
    h=s3(e['sharh'][:1500]); own=len(h&SK[n])/max(1,len(SK[n]))
    c=collections.Counter()
    for x in h:
        if len(iv.get(x,()))<60:
            for q in iv.get(x,()): c[q]+=1
    best=max(c,key=lambda q:len(h&SK[q])/max(8,len(SK[q]))) if c else n
    bv=len(h&SK[best])/max(8,len(SK[best]))
    if own>=.45 and own>=bv-.12: r[n]=e['sharh']
    elif bv>=.7 and best!=n: seen[best]+=1; badl.append((n,best,round(own,2),round(bv,2),e['sharh'][:90])); r.setdefault(best,e['sharh'])
    else: badl.append((n,None,round(own,2),round(bv,2),e['sharh'][:90]))
print('riyad sharh kept',len(r),'of',len(d['entries']),'problem',len(badl)); print(badl[:12])
SH['riyad']=(d['source'],r,{k:DIA.sub('',x) for k,x in r.items()})
for b,x in X.items():
    title,S,plain=SH.get(b,('',{},{})); L=dict(res[b]); ent=[]
    for n in x['nums']:
        t=x['T'][n]; ws=IS.words(t); nn=[]
        for sg in L[n]:
            for lv in sg:
                for m in lv:
                    if m.get('mub') or m['e']<=m['s']: continue
                    i=IDS.get(m['id'],-1) if m['id'] is not None else -1
                    nn.append([m['s'],m['e']-m['s'],i])
        nn.sort(); n2=[]
        for q in nn:
            if n2 and q[0]<n2[-1][0]+n2[-1][1]: continue
            n2.append(q)
        names=[(a,a+l) for a,l,_ in n2]; g=[];cov=[]
        if n in plain:
            for a,l,gl in G.sharh_gloss(t,plain[n],ws,names):
                if any(not(a+l<=p or a>=p+y) for p,y in cov): continue
                cov.append((a,l)); g.append([a,l,gl,0])
        for a,l,rr in G.nih_gloss(t,ws,ix,names,0):
            if any(not(a+l<=p or a>=p+y) for p,y in cov): continue
            cov.append((a,l)); e=rr['ex']; e=e if len(e)<600 else e[:600].rsplit(' ',1)[0]+'…'
            g.append([a,l,'«'+rr['q']+'»\n'+e,f"النهاية في غريب الحديث والأثر، لابن الأثير — مادة ({rr['root']}) — ج{rr['page'][0]} ص{rr['page'][1]}"])
        g.sort(key=lambda z:z[0]); e=dict(num=n)
        if n in S: e['sharh']=S[n]
        if n2: e['n']=n2
        if g: e['g']=g
        e['len']=len(t); ent.append(e); st[b,'sharh']+=n in S; st[b,'gl']+=len(g); st[b,'hg']+=bool(g); st[b,'linked']+=sum(q[2]>=0 for q in n2); st[b,'un']+=sum(q[2]<0 for q in n2)
    OUT[b]=dict(source=title,entries=ent)
print(st); pickle.dump((OUT,IDS,X),open('pack2.pkl','wb'))
