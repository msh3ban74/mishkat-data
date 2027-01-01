import pickle,collections,sys
from graph import *
d=DB(); res=pickle.load(open('res.pkl','rb'))
seen=collections.Counter()
want=sys.argv[1:] 
agg=collections.defaultdict(collections.Counter)
for b,R in res.items():
    for num,segs in R:
        for sg in segs:
            for lv in sg:
                for m in lv:
                    nm=((m['rel'] or '')+' '+' '.join(m['toks'])).strip()
                    if m.get('dom') and m['id'] is None: agg[nm][tuple(sorted(m['dom'].items(),key=lambda z:-z[1])[:5])]+=1
for nm,_ in collections.Counter({k:sum(v.values()) for k,v in agg.items()}).most_common(60):
    print('##',nm,sum(agg[nm].values()))
    for t,c in agg[nm].most_common(2): print('    ',c,[(i,v,d.P[i]['name'][:38].strip()) for i,v in t])
for n in ['عبيد الله بن عبد الله بن عتبه','اسماعيل بن عليه','ابي التياح','عماره بن عمير','طارق بن شهاب']:
    print(n,d.cands(n)); 
    for p in d.P:
        if ' '.join(n.split()[-2:]) in norm(p['name'])[:60]: print('   ',p['id'],p['name'][:70],vars(d.Q[p['id']]))
