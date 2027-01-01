import pickle,collections,sys
from graph import *
d=DB(); res=pickle.load(open('res.pkl','rb'))
agg=collections.defaultdict(collections.Counter); ex={}
for b,R in res.items():
    for num,segs in R:
        for sg in segs:
            for k,lv in enumerate(sg):
                for m in lv:
                    nm=((m['rel'] or '')+' '+' '.join(m['toks'])).strip()
                    if m.get('dom') and m['id'] is None:
                        t=tuple(i for i,_ in sorted(m['dom'].items(),key=lambda z:-z[1])[:4])
                        ctx=(' '.join(sg[k-1][0]['toks']) if k else 'AUTH')+' > '+' | '+(' '.join(sg[k+1][0]['toks']) if k+1<len(sg) else 'END')
                        agg[nm][t]+=1; ex.setdefault((nm,t),(b,num,ctx,[round(v,1) for v in sorted(m['dom'].values(),reverse=True)[:4]],m.get('weak')))
N=int(sys.argv[1]) if len(sys.argv)>1 else 45
pairs=collections.Counter({(nm,t):c for nm,v in agg.items() for t,c in v.items()})
for (nm,t),c in pairs.most_common(N): print(c,nm,ex[(nm,t)],[(i,d.P[i]['num'],d.P[i].get('ed'),d.P[i]['name'][:38].strip()) for i in t])
print(sum(pairs.values()))
