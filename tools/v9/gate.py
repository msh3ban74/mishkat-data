import math,collections
from tkparse import norm,DIA
import re
AR=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
def grams(t):
    w=norm(t).split(); return {' '.join(w[i:i+2]) for i in range(len(w)-1)}
class Gate:
    def __init__(s,T):
        s.T=T; s.nums=sorted(T); s.G={n:grams(x) for n,x in T.items()}; s.ix=collections.defaultdict(set)
        for n,g in s.G.items():
            for x in g: s.ix[x].add(n)
        N=len(T); s.w={x:math.log(N/len(v)) for x,v in s.ix.items() if len(v)<=40}
        s.cap={n:4+sum(s.w.get(x,0) for x in g) for n,g in s.G.items()}
    def score(s,text,n,head=None):
        g=grams(DIA.sub('',text if head is None else text[:head])); c=collections.Counter()
        for x in g:
            if x in s.w:
                for m in s.ix[x]: c[m]+=s.w[x]
        sc={m:v/s.cap[m] for m,v in c.items()}
        b=max(sc,key=sc.get) if sc else None
        return sc.get(n,0),(sc[b] if b else 0),b
def label(x):
    m=re.match(r'^\s*[\[(]?\s*(\d{1,4})\s*[\])]?\s*[-–—]\s',x.translate(AR)); return int(m.group(1)) if m else None
def keep_old(G,n,x):
    l=label(x)
    if l is not None and l!=n: return False
    o,b,_=G.score(x,n); return o>0.02 and o>=b*.95
