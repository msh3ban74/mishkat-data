import pickle,collections,re,random,sys
from graph import *
d=DB(); ent=pickle.load(open('tuhfa.pkl','rb')); res=pickle.load(open('res.pkl','rb')); tl=pickle.load(open('tlink.pkl','rb'))
R={(b,n):s for b,L in res.items() for n,s in L}
def rn(x,cache={}):
    if x in cache: return cache[x]
    y=re.sub(r'-.*?(-|$)',' ',x or ''); y=re.sub(r'\[.*?\]|\(.*?\)|ويقال[^،,]*|رضي.*|أم المؤمنين|أمير المؤمنين',' ',y)
    w=norm(y).split(); r=None
    for n in (30,14,10,8,6,4):
        c=d.cands(' '.join(w[:n])) if len(w)>=min(n,4) or n==4 else {}
        if c:
            t=max(c.values()); top=[i for i,v in c.items() if v==t]
            if len(top)==1: r=top[0]
            elif len(top)<=4:
                top.sort(key=lambda i:-len(d.P[i]['T'])-len(d.P[i]['S'])); a,b=top[:2]
                if len(d.P[a]['S'])+len(d.P[a]['T'])>8*(len(d.P[b]['S'])+len(d.P[b]['T'])+1): r=top[0]
            break
    cache[x]=r; return r
ok=dif=0; bad=[]; st=collections.Counter()
for (b,n),(i,si) in tl.items():
    e=ent[i]; segs=[s for s in R[(b,n)] if len(s)>=3]
    if si>=len(segs): continue
    sg=segs[si]; C=rn(e['comp']); T=rn(e['tab'])
    L=len(sg)
    for role,X in(('comp',C),('tab',T)):
        if X is None: continue
        for k in range(L):
            if role=='comp' and k!=L-1: continue
            if role=='tab' and k not in(L-2,L-1,L-3): continue
            for m in sg[k]:
                if not m['toks'] : continue
                c=d.cands(' '.join(m['toks'])); 
                if X in c and c[X]>=max(c.values())-1:
                    if m['id'] is None: st[role,'amb']+=1
                    elif m['id']==X: st[role,'ok']+=1
                    else:
                        # tab may legitimately be another namesake in the chain
                        if role=='tab' and any(mm['id']==X for lv in sg for mm in lv): continue
                        st[role,'dif']+=1; bad.append((role,b,n,' '.join(m['toks']),d.P[m['id']]['name'][:45],'T:',d.P[X]['name'][:45],(m['lt'],m['rt']),' | '.join(' '.join(mm['toks']) for lv in sg for mm in lv)))
print(st); random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
for z in random.sample(bad,min(60,len(bad))): print(*z)
pickle.dump(bad,open('bad2.pkl','wb'))
