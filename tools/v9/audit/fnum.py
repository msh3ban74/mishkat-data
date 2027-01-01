import pickle,re,collections
exec(open('/home/claude/work/audit/apply.py').read().split("pickle.dump(B,")[0])
B=pickle.load(open('/home/claude/work/py/books.pkl','rb'))
sg=lambda t:re.sub('[\u064b-\u0652]','',t).replace('\n','|')
for b in ['bukhari','abudawud','tirmidhi','nasai','ibnmajah']:
    R=refsrc(b)[0]; F={}
    for r in R:
        if r[0]=='F' and r[1].isdigit(): F[int(r[1])]=r[2]
    T=B[b]['T']; bi={n:set(zip(W(t),W(t)[1:])) for n,t in T.items()}; inv=collections.defaultdict(list)
    for n,s in bi.items():
        for g in s: inv[g].append(n)
    L=[]
    for n,t in F.items():
        if n not in T: continue
        w=W(t); gp=set(zip(w,w[1:]))
        if len(gp)<5: continue
        c=len(gp&bi[n])/len(gp); d=len(gp&bi[n])/max(1,len(bi[n]))
        if c<.8 and d<.8:
            k=collections.Counter(q for g in bi[n] if len(inv[g])<60 for q in inv[g]); dup=max(((len(bi[n]&bi[q])/max(1,len(bi[n])),len(bi[n]&bi[q])/max(1,len(bi[q])),q) for q,_ in k.most_common(6) if q!=n),default=(0,0,0))
            near=max((len(gp&bi[q])/len(gp),q) for q in range(n-3,n+4) if q in bi and q!=n)
            L.append((n,round(c,2),round(d,2),'dup',round(dup[0],2),dup[2],'near',round(near[0],2),near[1],sg(t)[:120],'<>',sg(T[n])[:120]))
    print('==',b,len(F),len(L)); [print('  ',*x) for x in L if x[4]>.8 or x[1]<.6]
