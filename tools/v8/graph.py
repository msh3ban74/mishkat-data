# -*- coding: utf-8 -*-
import pickle,re,collections,sys,os
from tkparse import norm
from names import elems
REL=re.compile(r'^(?:و?(?:ابيه|ابوه|امه|جده|جدته|جد ابيه|جد ابي|عمه|عمته|عم ابيه|خاله|خالته|اخيه|اخوه|اخته|ابنه|ابنته|مولاه|مولاته|مولاها|زوجه|زوجته|زوجها|امراته|بن اخيه|بن اخته|بن عمه|بن خاله|بن ابنه|بن ابنته|اخيه لامه|لامه|ابيها|ابوها|اخيها|اخوها|جدها|عمها|ابنها|بن اخيها|بن اختها|حفيده|صهره|ختنه|شيخه|كاتبه|ربيبه|سبطه|الصحابي|ام المومنين|امير المومنين)\s+)+')
LINKW=set('ويقال يقال مولاهم والد وهو وقيل قيل ثم من صاحب نزيل ويعرف المعروف يعرف بالمعروف وكان كان حليف يكني واسمه اسمه واسم اخو اخوه وابن عم خال ابنه زوج غير منسوب له صحبه سكن نزل قاضي اهل مات في قال البخاري'.split())
STOPN=set('قال حدثنا روي اخبرنا')
class Pn: pass
def mkperson(p):
    h=p['head']
    h=re.split(r'\.\s|\. ?$|روى|وهي والدة|وهو والد|والد |أخو |وأخو|له صحبة|، ابن أخي|، ابن عم|، ابن أخت|، جد |، عم |، خال |وأمه|أمه ',h,1)[0] if len(h)>30 else h
    h=re.sub(r'(?<=\S) - .*? - ',' ',h)
    h=re.sub(r'^\s*(تمييز|وهم|ومن الأوهام|كد|ز \d+)\W*','',h)
    h=re.sub(r'.*شيخ آخر يقال له\W*','',h)
    h=h.replace('#',' ')
    h=re.sub(r'(?:،|\s)\s*(?:مولى|والد|والدة|أخو|أخي|عم|جد|خال|خادم|صاحب|راوية|كاتب|أمير|من أصحاب|من ولد|من آل|ابن أخي|ابن أخت|ابن عم|ابن خال|ابن امرأة|ابن بنت|زوج|زوجة|امرأة|ختن|صهر|حليف|أخت|قاضي|حديث|عن|إمام|مؤذن|رضيع|جار|وصي|قائد|غلام|شقيق الأول)\s+(?!الد)[^،,]*',' ، ',h) if not h.strip().startswith(('مولى','أخو')) else h
    segs=re.split(r'[،,:(]|ويقال|وقيل|ثم ',h)
    h=re.sub(r'(?<![\u0621-\u064a])ب(?=(?:ابن|أبي)\s)','',h); h=re.sub(r'(المعروف|يعرف|ويعرف|عرف)\s+(?:أبوه\s+)?ب(?=\S{3})',r'\1 ',h)
    q=Pn(); mm=re.search(r'مولى ([^،:.]{2,40})',p['head']); q.maw=set(norm(mm.group(1)).split()) if mm else set(); q.id=p['id']; q.ism=None; q.fa=[]; q.kun=set(); q.laq=set(); q.oth=set(); q.falt=set(); q.h=h
    first=True
    for sgi,sg in enumerate(segs):
        es=elems(sg)
        for k,(t,v) in enumerate(es):
            if v in LINKW: continue
            if t=='B':
                if first: q.fa.append(v)
                else: q.falt.add(v)
            elif t=='K': q.kun.add(v)
            else:
                if q.ism is None and k==0 and first: q.ism=v
                elif t=='L': q.laq.add(v)
                else: q.oth.add(v)
        first=False
    if q.ism is None: q.ism=sorted(q.kun)[0] if q.kun else ''
    q.all={q.ism}|set(q.fa)|q.falt|q.kun|q.laq
    q.sig=set(p['sig'])
    return q
VOC=None
def mention(s):
    n=REL.sub('',norm(s))
    n=re.sub(r'^(?:ابو|ابي)ه?\s*$','',n)
    return elems(n,True)
def compat(es,q):
    """0 = no; higher better"""
    if not es: return 0
    sc=1;fi=-1;hasI=False
    es=[(t,v) for t,v in es if v not in LINKW]
    for k,(t,v) in enumerate(es):
        if t=='K':
            if v in q.kun or v==q.ism: sc+=2
            elif k==0: return 0
            elif q.kun: return 0
            else: sc-=1
        elif t=='B':
            if v in q.fa[fi+1:]:
                i=q.fa.index(v,fi+1)
                sc+= 3 if i==fi+1 else 1
                fi=i
            elif v in q.falt: sc+=1
            else: return 0
        elif t=='I' and not hasI:
            hasI=True
            if v==q.ism: sc+=3
            elif v in q.laq and k>0: sc+=1
            else: return 0
        else:
            if v==q.ism and k==0: sc+=3; hasI=True
            elif v in q.laq: sc+=2
            elif v in q.fa or v in q.falt or v in q.oth: sc+=1 if k else 0
            elif k==0: return 0
            else: sc-=2
    return max(sc,0) if sc>0 else 0
def keyelems(es): return [v for t,v in es if v not in LINKW]
class DB:
    def __init__(s):
        s.P,s.X=pickle.load(open('/home/claude/work/py/'+os.environ.get('TK','tk2.pkl')+'','rb'))
        s.dead=set()
        for p in s.P:
            h=p['head']
            if re.search(r'الأوهام|^\W*وهم',h[:40]): s.dead.add(p['id'])
            elif not p['T'] and not p['S'] and re.search(r'(تقدم|يأتي|سيأتي|تقدمت|تأتي)',h[-60:]+p['tail'][-80:]) : s.dead.add(p['id']); s.X.append(dict(raw=h))
        s.Q=[mkperson(p) for p in s.P]
        ix0=collections.defaultdict(list)
        for p,q in zip(s.P,s.Q):
            if p['num'] is not None or p.get('ed'): ix0[q.ism].append(q)
        for p,q in zip(s.P,s.Q):
            if p['num'] is None and not p.get('ed') and not p['sig'][:1]==['ع']:
                if not q.fa or any(o.fa and o.fa[0]==q.fa[0] for o in ix0[q.ism]) or not re.match(r'[\u0621-\u064a]',p['name']): s.dead.add(p['id'])
        s.reindex()
        s.cache={}; s.alias=collections.defaultdict(set); s.loadalias(); s.cache={}
    def reindex(s):
        s.ix=collections.defaultdict(set)
        for q in s.Q:
            if q.id in s.dead: continue
            for v in {q.ism}|q.kun|q.laq|set(q.fa)|q.falt: s.ix[v].add(q.id)
    def loadalias(s):
        s.axlog=[]
        for p in s.P:
            if p['id'] in s.dead: continue
            for m in re.finditer(r'(?:المعروف|يعرف|ولقبه|لقبه|يلقب|الملقب|وعرف)\s*:?\s*(?:بـ?)?([^\s،,.:()]{3,12})(?:\s|[،,.]|$)',p['head']):
                a=norm(m.group(1))
                if a.startswith('بال'): a=a[1:]
                if len(a)>2 and not a.startswith(('ابو','ابي','بن','والد','صاحب')) and a not in('بابن','بذلك','بابي','بها','ايضا'): 
                    s.alias[a].add(p['id'])
                    if a.startswith('ب') and len(a)>4: s.alias[a[1:]].add(p['id'])
        for x in s.X:
            r=re.sub(r'\(\s*\d+\s*\)','',x['raw']).replace('\n#',' ').replace('\n',' ')
            r=re.sub(r'\s+',' ',r).strip()
            p=r.split(':',1)[0]
            from tkparse import parse_sig
            if ':' in r[:40] and parse_sig(re.sub(r'[^\u0621-\u064a4 ]',' ',p)): r=r.split(':',1)[1].strip()
            m=re.match(r'^(.{2,70}?)\s*[،,]?\s*(?:هو|اسمه|هي|اسمها|واسمه)\s*:?\s*(.{4,140})',r) or re.match(r'^([^:،,.]{2,40})\s*[:،]\s*(.{4,140})',r)
            if not m: continue
            a,b=m.group(1),m.group(2)
            b=re.split(r'[.،,]|يأتي|تقدم|وقد|المذكور|ويقال',b)[0]
            b=re.sub(r'^(هو|اسمه)\W*','',b)
            na=norm(a)
            if not na or len(norm(b).split())<2 or 'جماعه' in norm(b): continue
            c=s.cands(b)
            if not c: continue
            t=max(c.values()); top=[i for i,v in c.items() if v==t]
            if len(top)<=3:
                s.alias[re.sub(r'^(?:ابي|ابا) ','ابو ',na)].update(top); s.axlog.append((na,norm(b),top))
    def cands(s,text):
        k=text; maw=None
        nt=norm(text)
        if ' مولي ' in nt and not nt.startswith('مولي'):
            a,b=nt.split(' مولي ',1); maw={w for w in b.split() if w not in('بن','ال','بني')}; text=a
        if k in s.cache: return s.cache[k]
        es=mention(text); r={}
        ke=keyelems(es)
        if ke:
            # require first elem
            base=s.ix.get(ke[0],set())
            for i in base:
                c=compat(es,s.Q[i])
                if c>0:
                    if maw is not None:
                        hit=len(maw&s.Q[i].maw)
                        if hit==len(maw): c+=4
                        elif hit: c+=2
                        elif s.Q[i].maw: c=max(c-2,1)
                    r[i]=c
        na=re.sub(r'^(?:ابي|ابا) ','ابو ',REL.sub('',norm(text)))
        for i in s.alias.get(na,()): r[i]=max(r.get(i,0),6)
        s.cache[k]=r; return r
