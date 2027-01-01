exec(open('/home/claude/work/audit/final.py').read().split("if __name__")[0])
B=pickle.load(open('bak/books.pkl','rb')); TJA={}
def fin(t): 
    t=re.sub(r'PageV\d+P\d+|§|\ufeff|\[ص: ?[\d٠-٩]*\]?|\bms\d{3,}\b','',t); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r' *\n+ *','\n',t); t=re.sub(r'\n(?=[،.؛:»])','',t)
    t=re.sub(r'\n\s*[\[(\]\d]*\s*$','',t); return t.strip()
for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
    new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); U=pickle.load(open(f'U_{b}.pkl','rb')); x=B[b]
    old=dict(x['T']); ch=0
    for n,t in new.items():
        if b=='muslim' and n<=7: continue
        x['T'][n]=fin(t); ch+=1
        if n not in x['kb']:
            u=U[by[n][0]]; x['kb'][n]=(u['kit'],u['bab'])
    for n in list(x['T']): x['T'][n]=fin(x['T'][n])
    x['nums']=sorted(x['T'])
    # chapter of a number that was added takes the spelling already used next to it
    for n in x['nums']:
        if n not in old:
            i=x['nums'].index(n); a=x['kb'][x['nums'][i-1]]; z=x['kb'][x['nums'][min(i+1,len(x['nums'])-1)]]
            k,c=x['kb'][n]; sim=lambda p,q: C.norm(p)[:25]==C.norm(q)[:25]
            x['kb'][n]=(a[0] if not k or sim(a[0],k) else (z[0] if sim(z[0],k) else a[0]), a[1] if sim(a[1],c) else (z[1] if sim(z[1],c) else c))
            if not x['kb'][n][0]: x['kb'][n]=(next(x['kb'][m][0] for m in x['nums'][:i][::-1] if x['kb'][m][0]),x['kb'][n][1])
    tj={}
    if b=='bukhari':
        RS=refsrc(b)
        for n,(bab,t) in TJ.items():
            if n in x['T']: tj[n]=hw_style(tidy(transfer(tidy(t,b),[],RS)[0],b),b)
        ns=x['nums']
        for n,i in why.items():
            for c in i['cut']:
                w=W(c); 
                if len(w)<12: continue
                q=ns[ns.index(n)+1] if n!=ns[-1] else None
                if q and not(q in tj and re.search('[\u064b-\u0652]{1}',tj[q]) and len(re.findall('[\u064b-\u0652]',tj[q]))/len(tj[q])>.3 and len(tj[q])>.8*len(c)):
                    # the heading itself is shown as the chapter title; keep what follows it
                    tj[q]=fin(c)
        tj={n:fin(re.sub(r'^\W*$','',t)) for n,t in tj.items() if len(W(t))>=3}
    TJA[b]=tj; print(b,'numbers',len(x['nums']),'changed',ch,'tarjama',len(tj),'marks left',sum(bool(re.search('PageV|§|ms\d{3}|\[ص:',t)) for t in x['T'].values()))
pickle.dump(B,open('/home/claude/work/py/books.pkl','wb')); pickle.dump(TJA,open('tj.pkl','wb'))
import random; random.seed(3)
for n in random.sample(list(TJA['bukhari']),5)+[907]: print(n,B['bukhari']['kb'][n][1][:60],'||',TJA['bukhari'].get(n,'-')[:260].replace('\n','|'))
