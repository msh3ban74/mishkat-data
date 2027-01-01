# every word we removed must live elsewhere, be a heading/colophon, or be listed
exec(open('/home/claude/work/audit/final.py').read().split("if __name__")[0])
for b in ['bukhari','abudawud','nasai','ibnmajah','tirmidhi','malik','muslim']:
    new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); T={h['idInBook']:h['arabic'] for h in C.mine(b)}; A=dict(T); A.update(new); ns=sorted(A)
    G=collections.defaultdict(list)
    for n in ns:
        w=W(A[n])
        for g in zip(w,w[1:],w[2:]): G[g].append(n)
    bad=[]
    if b=='muslim':
        for n in T:
            w=W(T[n]); g=list(zip(w,w[1:],w[2:])); k=[x not in G for x in g]
            if g and sum(k)/len(g)>.12 and sum(k)>6: bad.append((n,round(sum(k)/len(g),2),' '.join(w[i] for i in range(len(k)) if k[i])[:160]))
    else:
        for n,i in why.items():
            for c in i['cut']:
                if not re.search('حدثن|اخبرن|انبان',C.norm(c)): continue
                w=W(c); g=list(zip(w,w[1:],w[2:])); k=[not any(abs(m-n)<30 for m in G.get(x,())) for x in g]
                if g and sum(k)/len(g)>.3: bad.append((n,round(sum(k)/len(g),2),len(w),re.sub('\n','|',c)[:330]))
    print('==',b,len(new),'lost',len(bad)); 
    for x in bad[:25]: print('  ',x)
    if b=='muslim': print([n for n in range(1,3034) if n not in new],[n for n in range(1,3034) if n not in A])
