import re,json,collections,difflib,pickle
from toc import *
NUMRE=r'[\[(]?[\d٠-٩]{1,4}[\])]?'
def R(a,c): return difflib.SequenceMatcher(None,a,c).ratio()
out={}; rep={}; CUTS=[]
for b in F:
    H,P,res,st,bad=mapbook(b); nums=list(H); kb={}
    for n in nums:
        if n in res: p=P[res[n]]; kb[n]=(p['kit'],p['bab'])
    # unmatched: only when both neighbours agree
    for i,n in enumerate(nums):
        if n in kb: continue
        a=next((kb[m] for m in nums[:i][::-1] if m in kb),None); c=next((kb[m] for m in nums[i+1:] if m in kb),None)
        kb[n]=a if a==c and a else ((a[0],'') if a and c and a[0]==c[0] else ('',''))
    # isolated outliers (single hadith thrown into a far kitab)
    for i in range(1,len(nums)-1):
        a,c,d=kb[nums[i-1]],kb[nums[i]],kb[nums[i+1]]
        if c[0]!=a[0] and a[0]==d[0]: kb[nums[i]]=(a[0],a[1] if a==d else '')
    cut=collections.Counter(); ex=[]
    T={}
    for i,n in enumerate(nums):
        t=H[n]['arabic']; t0=t
        t=re.sub('[\u200c\u200b\u200d\u200e\u200f\ufeff]','',t); t=re.sub(r' +،',' ،',t); t=re.sub(r'\s+([،.])',r'\1',t); t=re.sub(r'،\s*،','،',t)
        t=t.replace('وَابْنُ، بَشَّارٍ','وَابْنُ بَشَّارٍ')
        nx=nums[i+1] if i+1<len(nums) else None
        if nx is not None:
            # glued following hadith
            for m in re.finditer(r'\n\s*([٠-٩\d]{1,4})\s*[-–]\s*',t):
                if int(m.group(1).translate(AD))==nx:
                    a=norm(t[m.end():m.end()+220]); c=norm(H[nx]['arabic'][:220])
                    if R(a,c)>.6: t=t[:m.start()]; cut['hadith']+=1; break
            # glued heading(s) of the following chapter
            for _ in range(4):
                ls=t.rstrip().rsplit('\n',1)
                if len(ls)<2: break
                l=ls[1].strip(); nl=norm(l); 
                if not nl or len(l)>260: break
                heads=[norm(kb[nx][1]),norm(kb[nx][0])]
                isb=bool(re.match(r'^(باب|كتاب|ابواب|ذكر )',nl)) and not re.search(r'(حدثنا|اخبرنا|قال رسول)',nl)
                sm=max([R(nl,h) for h in heads if h] or [0])
                q=re.search(r'["«»“”]|ﷺ|قال',DIA.sub('',l)) is not None
                if (not isb and not q and sm>.86) or (isb and (sm>.5 or re.match(r'^\W*'+NUMRE+r'?\W*[-–]?\W*(باب|كتاب)',DIA.sub('',l)))): t=ls[0]; cut['bab']+=1; CUTS.append((b,n,round(sm,2),l))
                elif re.match(r'^[\[(]?\d{1,4}[\])]?\s*[-–]?\s*$',l.translate(AD)): t=ls[0]; cut['num']+=1
                else: break
        t=t.strip()
        T[n]=t
        if t!=t0 and len(ex)<3 and len(t0)-len(t)>20: ex.append((n,t0[len(t)-20:][:150]))
    out[b]=dict(nums=nums,T=T,kb=kb); print(b,dict(st),dict(cut),ex)
    print('   kit order',[k for k in dict.fromkeys(kb[n][0] for n in nums)][:6],'nokit',sum(not kb[n][0] for n in nums),'nobab',sum(not kb[n][1] for n in nums))
pickle.dump(out,open('books.pkl','wb'))

import random
random.seed(1)
for c in random.sample([c for c in CUTS if c[2]<.8],30): print(c)
print(len(CUTS))
