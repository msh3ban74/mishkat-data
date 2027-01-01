import pickle,re
from graph import *
d=DB(); R=pickle.load(open('rijal.pkl','rb')); k=0
for i,r in R.items():
    for f in('deathp','birth'):
        for z in r[f]:
            if z[0].replace('ال','') in r['taqrib']: continue
            t=re.sub(r'\s+',' ',re.sub(r'\(\s*\d+\s*\)|#','',d.P[i]['head']+' ¶ '+d.P[i]['tail'])); q=' '.join(z[1].split()[:3]); m=t.find(q)
            pre=t[max(0,m-34):m] if m>=0 else '??'
            if re.search(r'(قال|وقال|وزاد)[^.،]{0,40}[:،]\s*$',pre): continue
            k+=1; print(i,' '.join(r['name'].split()[:3])[:20],'|',pre[-34:],'>>',z[1][:34])
print(k)
