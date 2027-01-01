from sharhbuild import *
from gate import *
import random
for b in META:
    INTRO.clear(); t,H,e,info=build(b); info.pop('_w',None); G=Gate(H); sus=[]
    for k,x in e.items():
        o,bs,w=G.score(x,k,1500)
        if bs>=.55 and o<.5*bs: sus.append((k,round(o,2),w,round(bs,2)))
    two=collections.Counter(x for x in e.values() if len(x)>80); print(b,len(e),info,'suspicious',len(sus),sus[:12],'twice',sum(v>1 for v in two.values()),'label',sum(1 for k,x in e.items() if label(x) not in(None,k)))
