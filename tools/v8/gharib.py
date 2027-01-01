# -*- coding: utf-8 -*-
import re,json,collections,pickle
from tkparse import norm,DIA
import isnad as IS
W=IS.W
def wl(w):
    return w[2:] if w.startswith('ال') and len(w)>4 else w
def strip_pre(w):
    for p in ('وبال','فبال','وال','فال','بال','كال','لل','ال'):
        if w.startswith(p) and len(w)-len(p)>=3: return w[len(p):]
    for p in('و','ف','ب','ل','ك'):
        if w.startswith(p) and len(w)>=5: return w[1:]
    return w
def nihaya():
    t=open('/home/claude/work/src/nihaya.txt',encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b ?','',t)
    out=[];root=None
    vol=pg=1
    parts=re.split(r'\n### \|+ ?',t)
    for p in parts:
        h,_,b=p.partition('\n'); m=re.match(r'^\((.{2,14})\)\s*$',h.strip())
        pgs=re.findall(r'PageV(\d+)P(\d+)',b)
        page=(int(pgs[0][0]),int(pgs[0][1])) if pgs else (vol,pg)
        if pgs: vol,pg=int(pgs[-1][0]),int(pgs[-1][1])+1
        else: page=(vol,pg)
        if not m: continue
        b=re.sub(r'\s*PageV\d+P\d+\s*\n?(?:# |~~)?',' ',b); b=b.replace('\n~~',' ').replace('\n# ','\n'); b=re.sub(r'^# ','',b)
        b=re.sub(r'«\d+»|\((?:ه|س|هـ|ه س|هـ س)\)|\(\d+\)','',b); b=re.sub(r'[ \t]+',' ',b)
        out.append(dict(root=m.group(1),b=b,page=page))
    return out
WEAK=set('اويءأؤئىآإ')
def rootmatch(root,w):
    r=[c for c in norm(root) if c not in 'اويء']; 
    r=[c for i,c in enumerate(r) if i==0 or c!=r[i-1]]
    if len(r)<2: return len(r)==1 and r[0] in w and len(w)<=6 and False
    i=0
    for c in w:
        if i<len(r) and c==r[i]: i+=1
    return i==len(r) and len(w)<=len(r)+6
SPL=re.compile(r'(?=\s(?:ومنه|وفي|وفيه|ومن حديث|وحديث|وجاء في|ويروى|والحديث الآخر)\s)')
DF=collections.Counter(); NDOC=[1]
def setdf(books):
    for b in books:
        for n,t in books[b]['T'].items():
            NDOC[0]+=1
            for w in {wl(strip_pre(x)) for x in norm(t).split()}: DF[w]+=1
def rare(w,lim=.008): return DF[wl(strip_pre(w))]<=lim*NDOC[0]
FORM=set('رسول الله صلى عليه وسلم النبي قال ان من في علي الي عن ما لا يا ولا'.split())
def index(df):
    ix={}; n=0
    for e in nihaya():
        b=e['b']
        qs=list(re.finditer(r'«([^«»]{4,400})»',b))
        for k,m in enumerate(qs):
            end=qs[k+1].start() if k+1<len(qs) else len(b)
            ex=b[m.end():end]
            ex=re.split(r'\s*(?:ومنه(?: الحديث| حديث| قوله| الأثر)|وفي (?:الحديث|حديث|رواية|صفته)|وفيه|\n|ومن (?:الأول|الثاني)|وحديث |والحديث الآخر|في حديث|حديث )',ex.strip(' .،:-'))[0].strip(' .،:-')
            if len(norm(ex).split())<1:
                continue
            q=norm(m.group(1)).split(); hit=[i for i,w in enumerate(q) if len(w)>2 and w not in FORM and rare(w) and rootmatch(e['root'],strip_pre(w))]
            # the word the author glosses must belong to this root
            if not hit or len(hit)>3: continue
            rec=dict(root=e['root'],q=m.group(1).strip(),ex=ex,page=e['page'])
            for i in hit:
                for a in (i-2,i-1,i):
                    if a>=0 and a+3<=len(q): ix.setdefault(tuple(wl(x) for x in q[a:a+3]),[]).append((i-a,rec))
                if len(q)==2: ix.setdefault(tuple(wl(x) for x in q),[]).append((i,rec))
            n+=1
    return ix,n
GL=re.compile(r'(?<![\u0621-\u064a])(أي|بمعنى|جمع|يعني|المراد|معناه|معناها|تصغير|وهي|وهو|هي|هو|وهم|هم|والمعنى|ضد|نوع من|واحد|ما |اسم )')
GS=re.compile(r'^(?:\s*[،.:])?\s*(أي|هو|هي|هم|بضم|بفتح|بكسر|بالضم|بالفتح|بالكسر|بضمتين|بفتحتين|بكسرتين|بفتحات|جمع|يعني|بمعنى|بتشديد|بالتشديد|بتخفيف|بالتخفيف|بسكون|بالسكون|المراد|معناه|مصدر|تصغير|بالتصغير|بالمهملة|بالمعجمة|بموحدة|بالموحدة|بمثناة|بنون|بالنون|بالمد|بالقصر|بالنصب|بالرفع|بالجر|من ال|من باب|على بناء|على وزن|بصيغة|وهو|وهي|ضبط|قال في النهاية|قال الخطابي|قال الجوهري|والمراد|اسم|نوع|شجر|واحد)(?![\u0621-\u064a])')
def sharh_gloss(text,sharh,ws,names):
    """(lemma) gloss pairs the commentator himself gives for words of this very hadith"""
    K=[wl(w[0]) for w in ws]; out=[]
    L=[]
    for m in re.finditer(r'\(([^()]{2,60})\)',sharh): L.append((m.group(1),m.start(),m.end()))
    paren=len(L)>=2
    if not paren:
        L=[]
        for m in re.finditer(r'(?<![\u0621-\u064a])(?:قوله|قولها|وقوله)\s*:?\s*(?:صلى الله عليه وسلم\s*)?["«(]?',sharh):
            # longest run that is literally in the hadith
            tl=[(norm(x.group()),x.end()) for x in W.finditer(sharh,m.end(),m.end()+90)]
            tl=[(a,b) for a,b in tl if a][:6]; best=0
            for s in range(len(K)):
                j=0
                while j<len(tl) and s+j<len(K) and wl(tl[j][0])==K[s+j]: j+=1
                best=max(best,j)
            if 1<=best<=4: L.append((sharh[m.end():tl[best-1][1]],m.start(),tl[best-1][1]))
            else: L.append((None,m.start(),m.end()))
    for i,(lem,s,e) in enumerate(L):
        if lem is None: continue
        lw=[wl(x) for x in norm(lem).split()]
        if not 1<=len(lw)<=4 or '"' in lem or ':' in lem: continue
        if not any(rare(x) for x in norm(lem).split()): continue
        g=sharh[e:(L[i+1][1] if i+1<len(L) else len(sharh))]
        g=re.split(r'\n|قوله|قولها',g)[0].strip(' ،.:"»')
        if len(norm(g).split())<3 or not GS.match(g) or not GL.search(g[:220]): continue
        if re.match(r'^(حدثنا|اخبرنا|حدثني|عن|ثنا|انا|نا|قال|قالت|باب|رواه|اخرجه|سمعت|سمع|وعن|حديث)$',lw[0]) : continue
        pos=[j for j in range(len(K)-len(lw)+1) if K[j:j+len(lw)]==lw]
        if not pos: continue
        j=pos[0]; a,b=ws[j][1],ws[j+len(lw)-1][2]
        if any(not(b<=x or a>=y) for x,y in names): continue
        if re.search(r'\bبن\b|(?<![\u0621-\u064a])(هو|وهو) (?:ابن|بن|أبو|عبد|محمد|سعيد)',norm(g[:60])) or re.search(r'(صدوق|ثقة|مقبول|من ال(?:ثالثة|رابعة|خامسة|سادسة|سابعة|ثامنة|تاسعة|عاشرة))',g[:200]): continue
        g=re.sub(r'\s+',' ',g)
        if len(g)>420:
            c=g[:420]; k=max(c.rfind('. '),c.rfind('، ')); g=(c[:k] if k>200 else c[:c.rfind(' ')])+'…'
        out.append((a,b-a,g))
    return out
def nih_gloss(text,ws,ix,names,isnad_end):
    K=[wl(w[0]) for w in ws]; out={}
    for L in(3,2):
        for j in range(len(K)-L+1):
            h=ix.get(tuple(K[j:j+L]))
            if not h or len(h[0][1]['q'].split())<L: continue
            if L==2 and not any(len(norm(r['q']).split())==2 for _,r in h): continue
            for off,rec in h:
                w=ws[j+off]
                if any(not(w[2]<=x or w[1]>=y) for x,y in names): continue
                # score: how much of the quotation is really in this hadith
                q=[wl(x) for x in norm(rec['q']).split() if x not in FORM] or ['#']; lo=max(0,j-len(q)-3); sc=len(set(q)&set(K[lo:j+len(q)+6]))/len(set(q))
                if sc<.6: continue
                o=out.get(w[1])
                if not o or sc>o[0]: out[w[1]]=(sc,w[2]-w[1],rec)
    return [(a,l,r) for a,(sc,l,r) in sorted(out.items())]
