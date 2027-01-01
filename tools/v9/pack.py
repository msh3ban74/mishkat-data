import json,gzip,pickle,collections,re,sys,random
from sharhbuild import *; import gharib as G; import isnad as IS
books=pickle.load(open('books.pkl','rb')); res,_=pickle.load(open('res2.pkl','rb')); R=pickle.load(open('rijal.pkl','rb')) 
IDS={i:k for k,i in enumerate(sorted(R))}
G.setdf(books); ix,n=G.index(None); print('nihaya quotes',n,'keys',len(ix))
OUT={}; stat=collections.Counter()
for b in books:
    title,H,new,info=build(b); info.pop('_w',None); H={n:books[b]['T'][n] for n in books[b]['nums']}
    v=Voc(b); old={e['num']:e['sharh'] for e in json.load(gzip.open(D+f'sharh_{b}.json.gz'))['entries']}
    S={};hit=tot=0
    for k,x in new.items():
        y,h,t=v.apply(x); hit+=h;tot+=t; S[k]=y
    plain=dict(new)
    if b in('malik','ibnmajah'):
        from gate import Gate,keep_old,grams
        G_=Gate(H); have={k:grams(DIA.sub('',x)) for k,x in S.items()}; order_=sorted(H); pos_={n:i for i,n in enumerate(order_)}
        if b=='malik':
            # here the former package already had one entry per report: those that quote their own matn lead
            OK={}
            for k,x in old.items():
                if k not in H or not keep_old(G_,k,x): continue
                o_,b_,_=G_.score(x,k)
                if o_>=.35 or k not in S: OK[k]=x
            seen_={}
            for k in sorted(OK):
                if OK[k] in seen_: del OK[k]; continue
                seen_[OK[k]]=k
            hv={k:grams(DIA.sub('',x)) for k,x in OK.items()}
            for k in list(S):
                if k in OK: continue
                ps=[]
                for q in S[k].split('\n'):
                    g_=grams(DIA.sub('',q))
                    if len(g_)>6 and any(len(g_&hv.get(m,set()))/len(g_)>.5 for m in order_[max(0,pos_[k]-10):pos_[k]+11]): continue
                    ps.append(q)
                S[k]='\n'.join(ps); plain[k]=DIA.sub('',S[k])
                if len(S[k])<40 or not keep_old(G_,k,S[k]): del S[k]; plain.pop(k,None); stat[b,'new-dropped']+=1
                else: stat[b,'new-fill']+=1
            for k,x in OK.items(): S[k]=x; plain[k]=DIA.sub('',x); stat[b,'kept-old']+=1
        else:
          for k,x in old.items():
            if k in S or k not in H or not keep_old(G_,k,x): continue
            g_=grams(DIA.sub('',x))
            if any(len(g_&have.get(m,set()))/max(1,len(g_))>.4 for m in order_[max(0,pos_[k]-8):pos_[k]+9]): stat[b,'old-dup']+=1; continue
            S[k]=x; plain[k]=DIA.sub('',x); have[k]=g_; stat[b,'kept-old']+=1
    kb=books[b]['kb']; nums=books[b]['nums']; ref={}
    # a hadith the commentator did not number: point to the one of the same chapter he explained
    for i,n_ in enumerate(nums):
        if n_ in S or not kb[n_][1]: continue
        c=None
        for j in range(i-1,max(-1,i-12),-1):
            if kb[nums[j]]!=kb[n_]: break
            if nums[j] in S: c=nums[j]; break
        if c is None:
            for j in range(i+1,min(len(nums),i+12)):
                if kb[nums[j]]!=kb[n_]: break
                if nums[j] in S: c=nums[j]; break
        if c is not None: ref[n_]=c
    ent=[]
    segs=dict(res[b]); ex=[]
    for n_ in nums:
        t=H[n_]; ws=IS.words(t); nn=[];names=[]
        for sg in segs.get(n_,[]):
            for lv in sg:
                for m in lv:
                    if m.get('mub') or m['e']<=m['s']: continue
                    names.append((m['s'],m['e'])); nn.append([m['s'],m['e']-m['s'],IDS[m['id']] if m['id'] is not None and m['id'] in IDS else -1])
        nn.sort(); nn2=[]
        for x in nn:
            if nn2 and x[0]<nn2[-1][0]+nn2[-1][1]: 
                if nn2[-1][2]==-1 and x[2]!=-1 and x[0]==nn2[-1][0]: nn2[-1]=x
                continue
            nn2.append(x)
        g=[]; cov=[]
        if n_ in plain:
            for a,l,gl in G.sharh_gloss(t,plain[n_],ws,names):
                if any(not(a+l<=x or a>=x+y) for x,y in cov): continue
                cov.append((a,l)); g.append([a,l,gl,0])
        for a,l,r in G.nih_gloss(t,ws,ix,names,0):
            if any(not(a+l<=x or a>=x+y) for x,y in cov): continue
            cov.append((a,l)); e=r['ex']; e=e if len(e)<600 else e[:600].rsplit(' ',1)[0]+'…'
            g.append([a,l,'«'+r['q']+'»\n'+e,f"النهاية في غريب الحديث والأثر، لابن الأثير — مادة ({r['root']}) — ج{r['page'][0]} ص{r['page'][1]}"])
        g.sort(); g=[x for x in g]
        e=dict(num=n_)
        if n_ in S: e['sharh']=S[n_]
        elif n_ in ref: e['ref']=ref[n_]
        if nn2: e['n']=nn2
        if g: e['g']=g
        e['len']=len(t)
        stat[b,'sharh']+=n_ in S; stat[b,'ref']+=('ref' in e); stat[b,'gl-sharh']+=sum(x[3]==0 for x in g); stat[b,'gl-nih']+=sum(x[3]!=0 for x in g); stat[b,'hadith-with-gl']+=bool(g); stat[b,'names']+=len(nn2); stat[b,'linked']+=sum(x[2]>=0 for x in nn2)
        ent.append(e)
        for x in g: ex.append((n_,t[x[0]:x[0]+x[1]],x[2][:130].replace('\n',' '),x[3] if x[3]==0 else 'N'))
    OUT[b]=dict(source=title,entries=ent)
    print(b,info,'tashkeel %.0f%%'%(100*hit/max(tot,1)),{k[1]:v_ for k,v_ in stat.items() if k[0]==b})
    random.seed(7)
    for z in random.sample(ex,14): print('    ',z)
pickle.dump((OUT,IDS),open('pack.pkl','wb'))
