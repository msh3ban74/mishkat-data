import pickle,sys,random
b,kind,mn,k=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
R,rw,out,cov=pickle.load(open(b+'.pkl','rb'))
def runs(mask):
    r=[];s=None
    for i,x in enumerate(list(mask)+[True]):
        if not x and s is None: s=i
        if x and s is not None: r.append((s,i)); s=None
    return r
L=[]
if kind=='extra':
    for o in out:
        for s,e in runs(o['hit']):
            if e-s>=mn: L.append((e-s,f"{b} {o['n']} [{s}-{e}/{len(o['w'])}] "+' '.join(o['w'][max(0,s-4):s])+' <<'+' '.join(o['w'][s:e][:45])+'>> '+' '.join(o['w'][e:e+4])))
elif kind=='miss':
    for i in range(len(R)):
        for s,e in runs([x in cov[i] for x in range(len(rw[i]))]):
            if e-s>=mn: L.append((e-s,f"{R[i][0]}{R[i][1]} [{s}-{e}/{len(rw[i])}] "+' '.join(rw[i][max(0,s-4):s])+' <<'+' '.join(rw[i][s:e][:45])+'>> '+' '.join(rw[i][e:e+4])))
print(len(L)); random.seed(5)
for x in (L if len(L)<=k else random.sample(L,k)): print(x[0],x[1])
