import pickle,re,collections
exec(open('/home/claude/work/audit/apply.py').read().split("pickle.dump(B,")[0])
B=pickle.load(open('/home/claude/work/py/books.pkl','rb')); res={}
for b in ['bukhari','abudawud','tirmidhi','nasai','ibnmajah','malik']:
    new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); U=pickle.load(open(f'U_{b}.pkl','rb')); T=B[b]['T']
    bi={n:set(zip(W(t),W(t)[1:])) for n,t in T.items()}; inv=collections.defaultdict(list)
    for n,s in bi.items():
        for g in s: inv[g].append(n)
    for n in T:
        if len(bi[n])<8: continue
        c=collections.Counter()
        for g in bi[n]:
            if len(inv[g])<60:
                for q in inv[g]: c[q]+=1
        dup=[(len(bi[n]&bi[q])/len(bi[n]),len(bi[n]&bi[q])/len(bi[q]),q) for q,_ in c.most_common(5) if q!=n]
        dup=[x for x in dup if x[0]>.9 and x[1]>.9]
        if not dup or n not in by: continue
        p=cuth('\n'.join(tidy(U[i]['t'],b) for i in by[n])); gp=set(zip(W(p),W(p)[1:]))
        if len(gp)<5: continue
        q=dup[0][2]; cn=len(gp&bi[n])/len(gp); dn=len(gp&bi[n])/len(bi[n])
        pq=set()
        if q in by: w=W(cuth('\n'.join(tidy(U[i]['t'],b) for i in by[q]))); pq=set(zip(w,w[1:]))
        cq=len(pq&bi[n])/max(1,len(pq))
        if (cn<.86 or dn<.7) and not(cn>.95): res.setdefault(b,[]).append((n,q,round(cn,2),round(dn,2),round(cq,2),p.replace('\n','|')[:150],re.sub('[\u064b-\u0652]','',T[n]).replace('\n','|')[:150]))
pickle.dump(res,open('wrong.pkl','wb'))
for b,L in res.items():
    print('==',b,len(L)); [print('  ',*x) for x in L]
