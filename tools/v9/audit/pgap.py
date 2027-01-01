import pickle,re,collections
exec(open('/home/claude/work/audit/apply.py').read().split("pickle.dump(B,")[0])
import io
B=pickle.load(open('/home/claude/work/py/books.pkl','rb')); TJA=pickle.load(open('tj.pkl','rb')); W2={}; dec=[]
for b in ['bukhari','abudawud','tirmidhi','nasai','ibnmajah','malik','muslim']:
    new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); U=pickle.load(open(f'U_{b}.pkl','rb')); T=B[b]['T']
    tw={n:W(t) for n,t in T.items()}; bi={n:set(zip(w,w[1:])) for n,w in tw.items()}; OWN=set()
    for s in bi.values(): OWN|=s
    for v in TJA[b].values(): w=W(v if isinstance(v,str) else ' '.join(v)); OWN|=set(zip(w,w[1:]))
    wr=[];gap=[]
    for n,ii in by.items():
        p=cuth('\n'.join(tidy(U[i]['t'],b) for i in ii)); w=W(p); gp=set(zip(w,w[1:]))
        if len(gp)<4 or n not in T: continue
        c=len(gp&bi[n])/len(gp); d=len(gp&bi[n])/max(1,len(bi[n]))
        if c<.78 and d<.78:
            best=max(((len(gp&bi[q])/len(gp),q) for q in range(n-4,n+5) if q in bi and q!=n),default=(0,0))
            dup=max(((len(bi[n]&bi[q])/max(1,len(bi[n])),q) for q in bi if q!=n and bi[n]&bi[q]),default=(0,0)) if c<.7 else (0,0)
            wr.append((round(c,2),round(d,2),n,(round(best[0],2),best[1]),(round(dup[0],2),dup[1]),p[:110].replace('\n','|'),re.sub('[\u064b-\u0652]','',T[n])[:110].replace('\n','|')))
        bad=[(w[i],w[i+1]) not in OWN for i in range(len(w)-1)]; i=0
        while i<len(bad):
            j=i; miss=0
            while j<len(bad) and (bad[j] or (j+1<len(bad) and bad[j+1]) or (j+2<len(bad) and bad[j+2])): miss+=bad[j]; j+=1
            if miss>=7: gap.append((miss,n,' '.join(w[max(0,i-3):i])+' <<'+' '.join(w[i:j+1])[:230]))
            i=j+1
    wr.sort(); gap.sort(reverse=True); dec.append((b,wr,gap)); print('==',b,'wrong?',len(wr),'gaps',len(gap))
pickle.dump(dec,open('pgap.pkl','wb'))
for b,wr,gap in dec:
    print('##',b)
    for x in wr: print('  W',*x)
    for x in gap: print('  G',*x)
