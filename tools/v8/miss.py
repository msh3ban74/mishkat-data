import pickle,re,collections,sys,random
from tkparse import norm,DIA
import isnad as IS
res,_=pickle.load(open('res2.pkl','rb')); books=pickle.load(open('books.pkl','rb'))
TR={'حدثنا','حدثني','اخبرنا','اخبرني','انبانا','انباني','ثنا','نا','انا','حدثناه','حدثنيه','عن','سمعت','سمع','حدثه','اخبره','نبانا'}
STOP=set('النبي رسول به ذلك هذا نبي الله بعض رجل ابيه امه جده عمه هو يحيي'.split())-{'يحيي'}
tot=collections.Counter(); ex=collections.defaultdict(list)
for b,L in res.items():
    for n,sgs in L:
        t=books[b]['T'][n]; ws=IS.words(t); cov=[(m['s'],m['e']) for sg in sgs for lv in sg for m in lv]
        end=max([e for s,e in cov] or [0])
        for i,w in enumerate(ws[:-1]):
            k=w[0]
            if k.startswith('و') and k[1:] in TR: k=k[1:]
            if k not in TR or w[1]>end: continue
            x=ws[i+1]; tot[b,'pos']+=1
            if any(s<=x[1]<e or (x[1]<=s<x[2]+14) for s,e in cov): tot[b,'ok']+=1
            elif x[0] in STOP or x[0] in TR or x[0].startswith('ان'): tot[b,'stop']+=1
            else: tot[b,'miss']+=1; ex[b].append((n,DIA.sub('',t[max(0,w[1]-50):x[2]+30]).replace('\n',' ')))
print(tot); random.seed(1)
for b in ex: 
    for z in random.sample(ex[b],9): print(b,z)
