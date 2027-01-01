# -*- coding: utf-8 -*-
import pickle,json,collections,re,sys
from graph import *; import edges as ED; import isnad as IS
from tkparse import norm
REV={'ابيه':'ابيه','ابي':'ابيه','ابوه':'ابيه','ابيها':'ابيه','جده':'جده','جدها':'جده','امه':'امه','امها':'امه','عمه':'عمه','عمها':'عمه','خاله':'خاله','خالها':'خاله','اخيه':'اخيه','اخوه':'اخيه','اخيها':'اخيه','اخته':'اخته','جدته':'جدته','عمته':'عمته','خالته':'خالته','مولاه':'مولاه','مولاته':'مولاته'}
class Solver:
    def __init__(s):
        s.d=DB(); IS.setvocab(s.d); s.names(); st=ED.run(s.d,s.defid,s.extra); s.E=s.d.E; s.auth=s.d.authS
        s.T=collections.defaultdict(dict); s.S=collections.defaultdict(dict)
        for (a,b),e in s.E.items(): s.T[a][b]=e; s.S[b][a]=e
        s.relT=collections.defaultdict(lambda:collections.defaultdict(set))
        for (a,b),e in s.E.items():
            for n in e['n']:
                nn=norm(n).split()
                if nn and nn[0] in REV and REV[nn[0]]==nn[0]: s.relT[a][nn[0]].add(b)
    def names(s): s.defid={}; s.extra={}
    def men_c(s,m,book):
        """candidates for mention (no relation) -> dict id:score"""
        t=' '.join(m['toks'])
        c=dict(s.d.cands(t))
        for a in m['ap']:
            # apposition : combine 'عبد العزيز' + 'بن محمد'
            txt=t+' '+' '.join(a)
            c2=s.d.cands(txt)
            c3=s.d.cands(' '.join(a))
            k={i:max(c2.get(i,0),0)+c3.get(i,0) for i in c if i in c2 or i in c3}
            if k: c=k
        return c
    def link(s,a,b,book):
        """strength of a narrating from b: 0 none,1 any,2 sig(book)"""
        e=s.T[a].get(b)
        if not e: return 0
        r=2 if (e['sig']&ED.SB.get(book,set()) or (book=='malik' and len({x[0] for x in e['ev']})==2)) else 1
        return r*2-(1 if e['amb'] else 0)   # 4 sig,3 sig-amb,2 any,1 any-amb
    def solve(s,seg,book):
        """seg: list of levels. sets m['dom'], m['id'], m['conf'] """
        L=seg
        base=[]
        for lv in L:
            row=[]
            for m in lv:
                if m.get('mub') or (m['rel'] and not m['toks']): row.append(None)
                else: row.append(s.men_c(m,book))
            base.append(row)
        # relation mentions: candidates depend on previous level
        for k,lv in enumerate(L):
            for j,m in enumerate(lv):
                if m['rel']:
                    c={}
                    if k>0:
                        for pj in range(len(L[k-1])):
                            for a in (base[k-1][pj] or {}):
                                R=REV.get(m['rel'])
                                fa=s.d.Q[a].fa
                                for b in s.relT[a].get(R,()): c[b]=max(c.get(b,0),8)
                                if R=='ابيه' and fa:
                                    for b in s.T[a]:
                                        q=s.d.Q[b]
                                        if (q.ism==fa[0] or fa[0] in q.kun) and (len(fa)<2 or not q.fa or q.fa[0]==fa[1]): c[b]=max(c.get(b,0),6)
                                elif R=='جده' and len(fa)>1:
                                    for b in s.T[a]:
                                        q=s.d.Q[b]
                                        if q.ism==fa[1] and (len(fa)<3 or not q.fa or q.fa[0]==fa[2]): c[b]=max(c.get(b,0),6)
                    if m['toks'] : 
                        cc=s.d.cands(' '.join(m['toks'])); 
                        c={i:v for i,v in c.items() if i in cc} or dict(cc)
                    base[k][j]=c
        n=len(L)
        dom=[[None if c is None else dict(c) for c in row] for row in base]
        full=[[None if c is None else dict(c) for c in row] for row in base]
        notes=[]
        # author constraint
        if book in ED.SB:
            for j,c in enumerate(dom[0]):
                if c:
                    k={i:v for i,v in c.items() if book in s.auth.get(i,())}
                    if k: dom[0][j]=k; L[0][j]['auth']=True
        # link tiers
        tier=[0]*(max(n-1,0))
        def prune(i,lv):
            """one pass arc consistency on link i at level lv; returns (A,B) new domains or None"""
            A,B=dom[i],dom[i+1]
            nA=[];nB=[]
            okB=[set() for _ in B]
            for a in A:
                if a is None: nA.append(None); continue
                na={}
                for x,v in a.items():
                    good=True
                    for jb,b in enumerate(B):
                        if b is None or not b: continue
                        y=[q for q in b if s.link(x,q,book)>=lv]
                        if not y: good=False; break
                    if good: na[x]=v
                nA.append(na)
            for jb,b in enumerate(B):
                if b is None: nB.append(None); continue
                nb={}
                for q,v in b.items():
                    if all(a is None or not a or any(s.link(x,q,book)>=lv for x in na) for a,na in zip(A,nA)): nb[q]=v
                nB.append(nb)
            if any(a is not None and a and not na for a,na in zip(A,nA)) or any(b is not None and b and not nb for b,nb in zip(B,nB)): return None
            return nA,nB
        for i in range(n-1):
            if all(c is None for c in dom[i]) or all(c is None for c in dom[i+1]) or any(c=={} for c in dom[i]+dom[i+1] if c is not None): tier[i]=0; continue
            for lv in (4,3,2,1):
                r=prune(i,lv)
                if r: tier[i]=lv; dom[i],dom[i+1]=r; break
        for _ in range(6):
            ch=False
            for i in list(range(n-1))+list(range(n-2,-1,-1)):
                if tier[i]:
                    r=prune(i,tier[i])
                    if r is None: 
                        nt=0
                        for lv in range(tier[i]-1,0,-1):
                            if prune(i,lv): nt=lv; break
                        tier[i]=nt; ch=True
                        continue
                    if r[0]!=dom[i] or r[1]!=dom[i+1]: ch=True
                    dom[i],dom[i+1]=r
            if not ch: break
        for k,lv in enumerate(L):
            for j,m in enumerate(lv):
                c=dom[k][j]; m['dom']=c; m['lt']=tier[k-1] if k>0 else (4 if m.get('auth') else 0); m['rt']=tier[k] if k<n-1 else 0
                m['ncand']=len(full[k][j]) if full[k][j] is not None else 0
                m['id']=None
                if c:
                    if len(c)==1: m['id']=next(iter(c))
                    else:
                        # strict score dominance w/ explicit wording
                        t=sorted(c.values(),reverse=True)
                        top=[i for i,v in c.items() if v==t[0]]
                        if len(top)==1 and t[0]-t[1]>=2 : m['id']=top[0]; m['dominance']=True
        return L
if __name__=='__main__':
    s=Solver(); import random; random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 2)
    tot=collections.Counter(); amb=collections.Counter(); emp=collections.Counter()
    res={}
    for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
        H=json.load(open(f'/home/claude/work/data/mishkat-data/books/{b}.json'))['hadiths']
        res[b]=[]
        for h in H:
            segs=IS.parse(h['arabic'])
            for sg in segs:
                s.solve(sg,b)
                for lv in sg:
                    for m in lv:
                        if m.get('mub'): tot[b,'mub']+=1; continue
                        k='id' if m['id'] is not None else ('amb' if m['dom'] else 'none')
                        tot[b,k]+=1
                        if k=='id': tot[b,'t%d%d'%(m['lt'],m['rt'])]+=1
                        nm=(m['rel'] or '')+' '+' '.join(m['toks'])
                        if k=='amb': amb[nm]+=1
                        if k=='none': emp[nm]+=1
            res[b].append((h['idInBook'],segs))
        print(b,{k[1]:v for k,v in tot.items() if k[0]==b})
    print(amb.most_common(70)); print(emp.most_common(70))
    pickle.dump(res,open('res.pkl','wb'))
