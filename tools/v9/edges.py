from graph import *
AUTH={'البخاري':'bukhari','مسلم':'muslim','ابو داود':'abudawud','الترمذي':'tirmidhi','النسايي':'nasai','بن ماجه':'ibnmajah'}
SB={'bukhari':{'خ','ع','خت'},'muslim':{'م','ع','مق'},'abudawud':{'د','ع','4'},'tirmidhi':{'ت','ع','4'},'nasai':{'س','ع','4'},'ibnmajah':{'ق','ع','4'}}
def best(c,slack=1):
    if not c: return []
    t=max(c.values()); return [i for i,v in c.items() if v>=t-slack]
def run(d,defid={},extra={}):
    ndef=0
    N=len(d.P); FULL=[{n:full for n,sg,full in p['S']} for p in d.P]
    d.E={}   # (student,teacher)->dict(sig=set, ev=set('T','S'), texts)
    d.authS=collections.defaultdict(set)   # shaykh id -> books
    Tc=[[(d.cands(n),n,sg) for n,sg,_ in p['T']] for p in d.P]
    Sc=[[(d.cands(n),n,sg) for n,sg,_ in p['S']] for p in d.P]
    # raw potential maps
    Tp=[collections.defaultdict(set) for _ in range(N)]; Sp=[collections.defaultdict(set) for _ in range(N)]
    for a in range(N):
        for c,n,sg in Tc[a]:
            for i in c: Tp[a][i].add(n)
        for c,n,sg in Sc[a]:
            for i in c: Sp[a][i].add(n)
    st=collections.Counter()
    d.amb=[]
    for a in range(N):
        for side,L in(('T',Tc[a]),('S',Sc[a])):
            for c,n,sg in L:
                if side=='S':
                    nn=norm(n)
                    m=re.match(r'^(الامام )?(البخاري|مسلم|ابو داود|الترمذي|النسايي|بن ماجه)$',nn)
                    if m: d.authS[a].add(AUTH[m.group(2)]); continue
                    if re.match(r'^(الجماعه|السته|الايمه السته)',nn):
                        ex=set()
                        raw=norm(FULL[a].get(n,n))
                        mm=re.search(r'(سوي|الا|غير|خلا)\s+(.{3,40})',raw)
                        if mm: ex={AUTH[k] for k in AUTH if k in mm.group(2)}
                        d.authS[a]|=set(SB)-ex; continue
                    if nn in('الاربعه','اصحاب السنن'): d.authS[a]|={'abudawud','tirmidhi','nasai','ibnmajah'}; continue
                if nn_skip(n): continue
                if not c and re.sub(r'^(ابي|ابا) ','ابو ',REL.sub('',norm(n))) not in extra: st['none']+=1; continue
                nn0=re.sub(r'^(ابي|ابا) ','ابو ',REL.sub('',norm(n)))
                fx=extra.get(nn0)
                if fx is None:
                    dd=defid.get(nn0)
                    if dd is not None and dd in c: fx=dd
                if fx is not None:
                    k=(a,fx) if side=='T' else (fx,a)
                    if k[0]!=k[1]:
                        e=d.E.setdefault(k,dict(sig=set(),ev=set(),amb=True,n=set())); e['sig']|=set(sg or []); e['ev'].add(side+'r'); e['n'].add(n); e['amb']=False; st['def']+=1
                    continue
                rec=[i for i in c if (a in Sp[i] if side=='T' else a in Tp[i])]
                pool=None
                if rec:
                    t=max(c[i] for i in rec); pool=[i for i in rec if c[i]>=t]
                    if len(pool)>1 and sg:
                        q=[i for i in pool if set(sg)&d.Q[i].sig or 'ع' in d.Q[i].sig]; pool=q or pool
                    how='rec'
                    # a non-reciprocal far better name match => ambiguous
                    if max(c.values())>t+2: how='rec?'
                else:
                    t=max(c.values()); pool=[i for i in c if c[i]==t]
                    if len(pool)>1 and sg:
                        q=[i for i in pool if set(sg)&d.Q[i].sig or 'ع' in d.Q[i].sig]; pool=q or pool
                    how='solo'
                st[(how,min(len(pool),3))]+=1
                if len(pool)>1: d.amb.append((a,side,n,sg,pool,how))
                for i in pool[:8]:
                    k=(a,i) if side=='T' else (i,a)
                    if k[0]==k[1]: continue
                    e=d.E.setdefault(k,dict(sig=set(),ev=set(),amb=True,n=set()))
                    e['sig']|=set(sg or []); e['ev'].add(side+('r' if how=='rec' else 's')); e['n'].add(n)
                    if len(pool)==1: e['amb']=False
    return st
def nn_skip(n):
    return len(norm(n))<3
if __name__=='__main__':
    d=DB(); st=run(d); print(st); print('edges',len(d.E),'both',sum(1 for e in d.E.values() if len({x[0] for x in e['ev']})==2)); print('auth',{b:sum(b in v for v in d.authS.values()) for b in SB})
    import random; random.seed(3)
    for a,s,n,sg,pool,how in random.sample(d.amb,25): print(d.P[a]['name'][:40],s,n,sg,how,[d.P[i]['name'][:40] for i in pool[:4]])
    pickle.dump((d.E,dict(d.authS)),open('edges.pkl','wb'))
