import pickle,re,sys
src=open('pass2.py').read(); exec(open('/home/claude/work/audit/apply.py').read().split("pickle.dump(B,")[0])
B=pickle.load(open('/home/claude/work/py/books.pkl','rb')); OUT={}
for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
    new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); U=pickle.load(open(f'U_{b}.pkl','rb')); T=B[b]['T']; L=[]
    for n,ii in by.items():
        if n not in T: L.append((0,0,n,'ABSENT','')); continue
        p='\n'.join(tidy(U[i]['t'],b) for i in ii); w=W(p); t=W(T[n])
        gp=set(zip(w,w[1:])); gt=set(zip(t,t[1:]))
        if len(gp)<4: continue
        c=len(gp&gt)/len(gp); d=len(gp&gt)/max(1,len(gt))
        if c<.62: L.append((round(c,2),round(d,2),n,p,T[n]))
    L.sort(); OUT[b]=L; print('==',b,'checked',len(by),'low',len(L))
pickle.dump(OUT,open('nm.pkl','wb'))
