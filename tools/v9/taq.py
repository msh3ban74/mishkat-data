# -*- coding: utf-8 -*-
import re,pickle,collections
from graph import *
from build import desig
GR=r'(?:ثقة|صدوق|مقبول|مقبولة|ضعيف|متروك|مجهول|مجهولة|مستور|لين|لا بأس|ليس|له صحبة|صحابي|صحابية|ثبت|إمام|لا يعرف|لا تعرف|كذاب|كذبه|متهم|من كبار|مخضرم|من ال|وثقه|مشهور|مات|بفتح|بضم|بكسر|بالت|بال|نزيل|سكن|له رؤية|حافظ|فقيه|منكر|واه|شيخ|معروف|مختلف|ضعفه|يقال|أحد|تكلم|رمي|وهو|وكان|أخو|مولى|قاضي|صاحب|حجازي|والد|ابن عم)'
def load():
    t=body()
    return t
def body():
    t=open('/home/claude/work/src/taqrib.txt',encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b','',t); t=re.sub(r'\n# PageV\d+P\d+','',t); t=re.sub(r'PageV\d+P\d+','',t); return t
def entries():
    t=body(); E=[]; SEEN=set()
    ps=re.split(r'\n### \|',t)
    for p in ps:
        m=re.match(r' ?(\d+) ?- *\n?(.*)',p,re.S)
        if not m: continue
        x=m.group(2)
        # drop cross refs '# [] ...'
        main=re.split(r'\n# \[\]',x)[0]
        refs=re.findall(r'\n?# \[\] ?([^\n]*(?:\n~~[^\n]*)*)',x)
        main=re.sub(r'\n(~~|# ?)',' ',main); main=re.sub(r'^\s*#','',main); main=re.sub(r'\s+',' ',main).strip()
        no=int(m.group(1))
        while no in SEEN: no=round(no+0.1,1)
        SEEN.add(no)
        E.append(dict(no=no,t=main,refs=[re.sub(r'\n~~',' ',r) for r in refs]))
    return E
def sigof(t):
    toks=t.split(); s=[]
    while toks:
        w=toks[-1].strip('.')
        if w=='تمييز': s.append(w); toks.pop(); continue
        r=desig(w) if w else None
        if r and w not in('ابن',) : s=r+s; toks.pop()
        else: break
    return s,' '.join(toks)
def nameof(t):
    m=re.search(r'(?<=\s)'+GR,t)
    n=t[:m.start()] if m and m.start()>8 else t[:60]
    return n.strip()
def mk(t,i):
    n=nameof(t); 
    n2=re.sub(r'\s(?=(?:أبو|أبا|أم)\s)',' ، ',n)
    n2=re.sub(r'ابن ، أبي','ابن أبي',n2); n2=re.sub(r'(ابن|بنت) ، أم','\\1 أم',n2)
    return mkperson(dict(id=i,head=n2,sig=[]))
if __name__=='__main__':
    E=entries(); print(len(E)); d=DB()
    Q=[]
    for k,e in enumerate(E):
        e['sig'],e['txt']=sigof(e['t']); q=mk(e['txt'],k); Q.append(q)
    def score(a,b):  # a taqrib b tk
        if a.ism!=b.ism:
            if a.ism in b.kun or b.ism in a.kun: s=1
            else: return -9
        else: s=2
        n=0
        for x,y in zip(a.fa,b.fa):
            if x==y: n+=1
            else: break
        s+=2*n
        if n<min(len(a.fa),len(b.fa)): s-=3
        if n==0 and a.fa and b.fa: s-=2
        if a.kun and b.kun: s+=2 if a.kun&b.kun else -1
        s+=min(len((a.laq)&(b.laq|b.oth)),4)*1.2
        return s
    byism=collections.defaultdict(list)
    for q in d.Q:
        if q.id in d.dead: continue
        byism[q.ism].append(q); 
        for k in q.kun:
            if k!=q.ism: byism[k].append(q)
    best={}
    for e,q in zip(E,Q):
        c=[(score(q,b)+ (2 if set(e['sig'])&set(d.P[b.id]['sig']) or (not d.P[b.id]['sig'] and 'تمييز' in e['sig']) else 0)+(1 if set(e['sig'])==set(d.P[b.id]['sig']) and e['sig'] else 0),b.id) for b in byism.get(q.ism,[])]
        c.sort(reverse=True); best[e['no']]=c[:4]
    # greedy by score with margin
    import bisect
    pos={p['id']:p['pos'] if p['pos']<1e6 else None for p in d.P}
    strong=sorted((no,pos[c[0][1]]) for no,c in best.items() if c and c[0][0]>=9 and (len(c)<2 or c[0][0]-c[1][0]>=3) and pos[c[0][1]] is not None)
    # robust monotone filter
    st2=[]
    for j,(no,ps) in enumerate(strong):
        w=sorted(x[1] for x in strong[max(0,j-7):j+8]); med=w[len(w)//2]
        if abs(ps-med)<40: st2.append((no,ps))
    nos=[x[0] for x in st2]
    def expect(no):
        j=bisect.bisect(nos,no); lo=st2[max(0,j-1)]; hi=st2[min(j,len(st2)-1)]
        return lo[1],hi[1]
    used={};res={}
    allc=[]
    for no,c in best.items():
        for s,i in c:
            lo,hi=expect(no); ps=pos[i]
            if ps is None: dd=0
            else: dd=0 if lo-2<=ps<=hi+2 else min(abs(ps-lo),abs(ps-hi))
            s2=s+(3 if dd==0 else 1 if dd<15 else 0 if dd<60 else (0 if s>=8 else -4))
            allc.append((s2,no,i,s,dd))
    allc.sort(reverse=True)
    for s2,no,i,s,dd in allc:
        if s2<6 and not (s>=3.2 and dd==0): continue
        if no in res or i in used: continue
        res[no]=(i,s2); used[i]=no
    # second pass: same first name, same symbols, same alphabetical slot
    tkfree=[q for q in d.Q if q.id not in used and q.id not in d.dead and pos[q.id] is not None]
    n2=0
    for e,q in zip(E,Q):
        if e['no'] in res or not e['sig']: continue
        lo,hi=expect(e['no'])
        c=[b for b in tkfree if b.id not in used and lo-8<=pos[b.id]<=hi+8 and (b.ism==q.ism or q.ism in b.kun or b.ism in q.kun) and set(d.P[b.id]['sig'])-{'تمييز'}==set(e['sig'])-{'تمييز'} and (not q.fa or not (b.fa+list(b.falt)) or set(q.fa)&(set(b.fa)|b.falt))]
        if len(c)==1: res[e['no']]=(c[0].id,7); used[c[0].id]=e['no']; n2+=1
    print('second pass',n2)
    OKM={1140,1500,1697,3874,4161,4205,5228,5633,7063,8070,8728,8730,8748}
    rej=0
    for e,q in zip(E,Q):
        r=res.get(e['no'])
        if not r or e['no'] in OKM: continue
        b=d.Q[r[0]]; sa=set(e['sig'])-{'تمييز'}; sb=set(d.P[b.id]['sig'])-{'تمييز'}
        alt=set(b.fa)|b.falt
        import difflib
        FAM={'سي':'س','ص':'س','عس':'س','كن':'س','مق':'م','خت':'خ','بخ':'خ','عخ':'خ','ر':'خ','ي':'خ','مد':'د','قد':'د','خد':'د','صد':'د','ل':'د','كد':'د','تم':'ت','فق':'ق'}
        sa={FAM.get(x,x) for x in sa}; sb={FAM.get(x,x) for x in sb}
        agree=sum(1 for x,y in zip(q.fa,b.fa) if x==y)+len(q.laq&(b.laq|b.oth))+2*len(q.kun&b.kun)
        r0=difflib.SequenceMatcher(None,q.fa[0],b.fa[0]).ratio() if q.fa and b.fa else 1
        bad=(q.ism!=b.ism and q.ism not in b.kun and b.ism not in q.kun)
        bad=bad or (q.fa and b.fa and q.fa[0]!=b.fa[0] and not(q.fa[0] in alt or b.fa[0] in (set(q.fa)|q.falt)) and not(r0>=.6 and agree>=1))
        bad=bad or (bool(sa and sb) and not(sa&sb) and not({'ع','4'}&(sa|sb)) and agree<2)
        if bad: 
            rej+=1; print('REJ',e['no'],e['txt'][:60],e['sig'],'||',d.P[b.id]['name'][:60],d.P[b.id]['sig']); del res[e['no']]
    print('rejected',rej)
    print('matched',len(res),'of',len(E),'tk unused',sum(1 for p in d.P if p['id'] not in used and p['id'] not in d.dead))
    un=[e for e in E if e['no'] not in res]
    print(len(un)); 
    import random; random.seed(1)
    for e in random.sample(un,40): print(e['no'],e['txt'][:90],e['sig'],[(round(s,1),d.P[i]['name'][:40]) for s,i in best[e['no']][:2]])
    print('---- low-score matches'); low=sorted(res.items(),key=lambda z:z[1][1])
    for no,(i,s) in low[:200:8]: print(no,round(s,1),next(e for e in E if e['no']==no)['txt'][:70],'||',d.P[i]['name'][:70])
    pickle.dump((E,res),open('taq.pkl','wb'))
