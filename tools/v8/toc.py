# -*- coding: utf-8 -*-
import re,json,collections,sys,difflib
from tkparse import norm,DIA
from sharhbuild import hw
SRC='/home/claude/work/src/'; D='/home/claude/work/data/mishkat-data/'
F={'bukhari':['bukhari.txt'],'muslim':['muslim.txt'],'abudawud':['b_abudawud2.txt','b_abudawud.txt'],'tirmidhi':['b_tirmidhi2.txt','b_tirmidhi.txt'],'nasai':['b_nasai.txt'],'ibnmajah':['b_ibnmajah.txt','b_ibnmajah2.txt'],'malik':['b_malik.txt']}
AD=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
def ttl(s):
    s=re.sub(r'<[^>]*>|PageV\d+P\d+|\bms\d+\b|\u200f|\u200e',' ',s); s=re.sub(r'\[ص: \d+\]|\(\d+\)|\[?\d+\]?\s*[-–]?\s*(?=(?:باب|كتاب|أبواب|\[))','',s.translate(AD)); s=re.sub(r'\s+',' ',s).strip(' -–[].:*()')
    return s
def parse(b,f):
    t=open(SRC+f,encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\n[ \u200f\u200e~]*\n+','\n',t); L=t.split('\n'); out=[];kit='';bab='';cur=None;pend=None
    i=0
    while i<len(L):
        l=L[i].rstrip(); lt=l.translate(AD)
        m=re.match(r'^### [|$ ]*(\d{1,4})(?: ?- ?\d+)? ?-?\s*$',lt) or (re.match(r'^# (\d{1,4}) - *$',lt) if b in('malik',) else None)
        if m:
            num=int(m.group(1)); cur=dict(num=num,kit=kit,bab=bab,t=''); out.append(cur); i+=1; continue
        if b=='muslim' and re.match(r'^### \$ +\D*(?:و?حدثن|و?أخبرن|\()',l):
            cur=dict(num=0,kit=kit,bab=bab,t=re.sub(r'^### \$ +','',l)); out.append(cur); i+=1; continue
        if l.startswith('###'):
            h=l; j=i+1
            while j<len(L) and L[j].startswith('~~'): h+=' '+L[j][2:]; j+=1
            h=ttl(re.sub(r'^### [|$ ]*','',h)); i=j
            if not h or re.match(r'^ص',h) or len(h)<3: continue
            n=norm(h)
            if re.match(r'^(كتاب|ابواب|المقدمه|مقدمه|بدء الوحي|افتتاح الكتاب)',n) and not re.match(r'^باب',n) and not (b=='tirmidhi' and False): kit=h; bab=''
            else: bab=h
            cur=None; continue
        if cur is not None: cur['t']+=' '+re.sub(r'^(# |~~)','',l)
        i+=1
    return out
def app(b): return {h['idInBook']:h for h in json.load(open(D+f'books/{b}.json'))['hadiths']}
def sim(a,c):
    a=set(a);c=set(c); return len(a&c)/max(1,min(len(a),len(c)))
def bgs(w): return set(zip(w,w[1:]))
def mapbook(b):
    H=app(b); nums=list(H); best=None
    for f in F[b]:
        P=parse(b,f)
        if best is None or len(P)>1.1*len(best): best=P
    P=best
    for p in P: p['t']=re.sub(r'<[^>]*>|PageV\d+P\d+|\bms\d+\b|@MATN@|@\w+@',' ',p['t'])
    if b=='muslim':
        # unit number (Abd al-Baqi) is inside '(1088)'
        u=0
        for p in P:
            m=re.match(r'\s*\(?\s*\((\d{1,4})\)',p['t']); 
            if m: u=int(m.group(1))
            p['num']=u
    pw=[bgs(hw(p['t'])[:80]) for p in P]; aw={n:bgs(hw(H[n]['arabic'])[:110]) for n in nums}
    by=collections.defaultdict(list)
    for i,p in enumerate(P): by[p['num']].append(i)
    inv=collections.defaultdict(list)
    for i,g in enumerate(pw):
        for x in g: inv[x].append(i)
    res={};st=collections.Counter(); bad=[]
    last=0
    for n in nums:
        c=by.get(n,[]) if b!='malik' else []
        s=max([(sim(aw[n],pw[i]),-i) for i in c] or [(0,0)])
        if s[0]>=.45: 
            i=-s[1]; 
            # earliest matching unit with the same number
            ii=[k for k in c if sim(aw[n],pw[k])>=.45]; res[n]=min(ii); st['num']+=1; last=res[n]; continue
        cc=collections.Counter()
        for x in aw[n]:
            L=inv.get(x,())
            if len(L)<60:
                for i in L: cc[i]+=1
        cand=[(sim(aw[n],pw[i]),-abs(i-last),i) for i,_ in cc.most_common(12)]
        cand=[z for z in cand if z[0]>=.5]
        if b not in('malik','muslim'): cand=[z for z in cand if abs(P[z[2]]['num']-n)<=12]
        if cand:
            top=max(z[0] for z in cand); z=max((z for z in cand if z[0]>=top-.12),key=lambda z:z[1]); res[n]=z[2]; st['text']+=1; last=z[2]
            if abs(P[z[2]]['num']-n)>3 and b!='malik': bad.append((n,P[z[2]]['num'],round(z[0],2)))
        else: st['none']+=1; bad.append((n,None,round(s[0],2)))
    return H,P,res,st,bad
if __name__=='__main__':
    for b in sys.argv[1:] or F:
        H,P,res,st,bad=mapbook(b)
        seq=[res[n] for n in H if n in res]; inv=sum(1 for a,c in zip(seq,seq[1:]) if c<a)
        print('==',b,'app',len(H),'print',len(P),'kitabs',len({p['kit'] for p in P}),'babs',len({(p['kit'],p['bab']) for p in P}),dict(st),'order-breaks',inv,'bad',len(bad),bad[:14])
        for p in P[::len(P)//4][:3]: print('    ',p['num'],'|',p['kit'],'|',p['bab'][:80])
