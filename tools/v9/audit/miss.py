import pickle,sys,collections,re
def runs(mask):
    r=[];s=None
    for i,x in enumerate(list(mask)+[True]):
        if not x and s is None: s=i
        if x and s is not None: r.append((s,i)); s=None
    return r
for b in sys.argv[1:]:
    R,rw,out,cov=pickle.load(open(b+'.pkl','rb'))
    G=set()
    for o in out:
        w=o['w']
        for j in range(len(w)-1): G.add((w[j],w[j+1]))
        for j in range(len(w)-2): G.add((w[j],w[j+2]))
    # shingles of refs by source
    S=collections.defaultdict(set)
    for r,w in zip(R,rw):
        for j in range(len(w)-3): S[tuple(w[j:j+4])].add(r[0])
    seen=set(); L=[]
    for i in range(len(R)):
        w=rw[i]
        for s,e in runs([x in cov[i] for x in range(len(w))]):
            if e-s<6: continue
            seg=w[s:e]; nov=sum((seg[j],seg[j+1]) not in G for j in range(len(seg)-1))/(len(seg)-1)
            two=sum(len(S[tuple(seg[j:j+4])])>1 for j in range(len(seg)-3))/(len(seg)-3)
            if nov<.25: continue
            k=tuple(seg[1:5]); 
            if k in seen: continue
            seen.add(k)
            # where: our hadith best matching this ref
            own=[o['n'] for o in out if any(v[1]==i for v in o['best'].values())][:2]
            L.append((round(two,1),e-s,round(nov,2),R[i][0]+R[i][1],own,' '.join(w[max(0,s-4):s])+' <<'+' '.join(seg[:50])+'>> '+' '.join(w[e:e+3])))
    L.sort(key=lambda x:(-x[0],-x[1])); print('==',b,len(L),'two-source',sum(x[0]>.5 for x in L))
    for x in L: 
        if x[0]>.5: print(*x)
