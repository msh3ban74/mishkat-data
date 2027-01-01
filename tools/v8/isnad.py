# -*- coding: utf-8 -*-
import re,json
from tkparse import norm,DIA
W=re.compile(r'[\u0610-\u061a\u0621-\u065f\u0670-\u06d3\u06d6-\u06ed\u200b-\u200f\u202a-\u202e\u2066-\u2069]+')
TR=set('حدثنا حدثني حدثناه حدثنيه حدثه حدثهم حدثته حدثها حدثهما حدثاه حدثانا حدثتني حدثتنا حدثت حدثكم حدثاني حدثوني اخبرنا اخبرني اخبرناه اخبرنيه اخبره اخبرهم اخبرته اخبرها اخبرهما اخبراه اخبراني اخبرانا اخبرتني اخبرتنا اخبرته اخبروني اخبروه انبانا انباني انباه ثنا نا انا ثني انبا نبا اناه سمعت سمع سمعنا سمعته سمعه سمعها سمعا سمعوا يسمع عن قرات حدثن خبرنا خبرني انبانيه'.split())
# trailing bare 'انا' only accepted in abudawud-like text (handled by param)
CONN=set('قال قالت قالا قالوا يقول تقول يقولان انه انها انهما انهم يحدث تحدث يخبر يخبره قلت كلاهما كلهم جميعا كله ان كان وكان ايضا به هذا الاسناد بهذا نحوه مثله املاء قراءه عليه وانا اسمع يذكر ذكر يرفعه رفعه له لنا لي انهن يحدثه يحدثهم وقال وقالت مره ثم زعم هكذا يبلغ روايه وقالا وقالوا قد'.split())
HON=[ 'رضي الله عنه','رضي الله عنها','رضي الله عنهما','رضي الله عنهم','رضي الله تعالي عنه','رضي الله تعالي عنها','رحمه الله','عليه السلام','ام المومنين','كرم الله وجهه','رضوان الله عليه','رضي اللله عنه','صاحب النبي','صاحب رسول الله','زوج النبي','صلي الله عليه وسلم','صلي الله عليه','وكان من اصحاب النبي','يعني','وهو','هو','نسبه']
RELW=set('ابيه ابي ابوه جده امه عمه خاله اخيه اخته جدته عمته خالته ابيها امها جدها عمها اخيها خالها مولاه مولاته زوجها ابويه عمومته اعمامه'.split())
STOPNAME=set('في علي الي من ما لا لم اذا اذ حين لما حتي او ثم كما مثل نحو انما فقال فقالت وقد قد بعد قبل يوم بهذا غير اني كنا كنت كانت جاء دخل خرج راي رايت اتي سيل سال سالت صلي نهي امر لو لقد بينما بينا بين ذات هل اين كيف متي الذي التي ذلك هذا هذه يا اللهم بلغه بلغني انا نحن هم هي وهم ليس كلما اول قول قوله عند مع مسجد منبر المنبر كتاب حديث الحديث ابواب باب حديثا واحد وجل رسول النبي نبي الله رجلا رجل امراه رجال ناس ناسا نفر شيخ قوم بعض غيره واحده جميعا كلاهما كلهم قال قالت يقول معني المعني لفظ بالاسناد الاسناد باسناده مرفوعا موقوفا اهل اصحاب اصحابه حدث ارسل بعث توفي مات قتل تزوج اشتري طلق اعتق قدم نزل صاحب جار سمعا معا ايضا املاء عليا'.split())-{'عليا'}
def words(t):
    return [(norm(m.group()),m.start(),m.end()) for m in W.finditer(t) if norm(m.group())]
def ishon(ws,i):
    for h in HON:
        hs=h.split()
        if [w[0] for w in ws[i:i+len(hs)]]==hs: return len(hs)
    return 0
NAMEHEAD=None   # set of known first names (isms, kunya second etc.)
def setvocab(d):
    global NAMEHEAD,LAQV
    NAMEHEAD=set()
    for q in d.Q:
        if q.ism: NAMEHEAD.add(q.ism)
        NAMEHEAD|={'ال'+x for x in q.laq}; NAMEHEAD.add('ال'+q.ism)
    for a in d.alias: NAMEHEAD.add(a)
    NAMEHEAD|={'حجاج','هداب','زكرياء','عماره','اسماعيل','طارق','سعيد','عطا','حسن','حسين','ليث'}
    NAMEHEAD={x for x in NAMEHEAD if not(x.startswith('و') and (x[1:] in NAMEHEAD or x[1:] in('بن','ابو','ابي','عبد')))}
    LAQV=set()
    for q in d.Q: LAQV|={'ال'+x for x in q.laq}
def strip_w(w):
    return w[1:] if w.startswith('و') and len(w)>3 else None
def isali(ws,j,T):
    nx=ws[j+1][0] if j+1<len(ws) else ''
    if nx=='بن': return True
    raw=DIA.sub('',T[ws[j][1]:ws[j][2]])
    return raw.endswith('ي') and j>0 and (istr(ws[j-1][0]) and ws[j-1][0] not in('سمعت','سمع','قرات')) and (not nx or istr(nx) or nx in('قال','وهو','رضي','ح','يعني') or bool(re.search(r'[،:,]',T[ws[j][2]:ws[j+1][1]])))
CM=('عبد','عبيد','هبه','ذي','ذو','ذا')
def name_at(ws,i,T,allow_w=False):
    """try parse a name starting at word i. returns (elements text, startchar,endchar,next i, tokens) or None"""
    n=len(ws)
    if i>=n: return None
    w=ws[i][0]; st=i; toks=[]; startch=ws[i][1]
    if allow_w and w.startswith('و'):
        w=w[1:]; 
        # start char after the waw (and its diacritics)
        s=ws[i][1]+1
        while s<ws[i][2] and DIA.match(T[s]): s+=1
        startch=s
    def atom(j,w):
        """one name atom at j -> (tokens,nextj)"""
        if j>=n: return None
        if w in('ابو','ابي','ابا','ام','بن','بنت','ابنه'):
            if j+1>=n: return None
            a=atom(j+1,ws[j+1][0])
            if a is None: return None
            return [w]+a[0],a[1]
        if w in CM and j+1<n and (w!='عبيد' or ws[j+1][0]=='الله') and ws[j+1][0] not in('بن',): return [w,ws[j+1][0]],j+2
        afterbin = j>0 and j>i and ws[j-1][0] in('بن','بنت','ابو','ابي','ابا','ام')
        if len(w)<2 or (w in TR and w!='ثني'): return None
        if afterbin:
            if w in('النبي','رسول','الله','رجل','قال','قالت','حدثنا','عن'): return None
        elif w=='علي' and isali(ws,j,T): return [w],j+1
        elif w in STOPNAME or w in CONN: return None
        return [w],j+1
    if w in RELW and not(w=='ابي' and i+1<n and ws[i+1][0] not in TR and ws[i+1][0] not in CONN and not ishon(ws,i+1)):
        # relation; may be followed by explicit name
        toks=[w]; j=i+1; end=ws[i][2]
        if j<n and ws[j][0] not in TR and ws[j][0] not in CONN and not ishon(ws,j) and (ws[j][0] in NAMEHEAD or ws[j][0] in('ابو','ابي','عبد','عبيد')) and gap_ok(T,end,ws[j][1]):
            r=name_at(ws,j,T)
            if r: return dict(rel=w,toks=r['toks'],s=startch,e=r['e'],nx=r['nx'],ap=r['ap'])
        return dict(rel=w,toks=[],s=startch,e=end,nx=j,ap=[])
    a=atom(i,w)
    if a is None: return None
    if w not in('ابو','ابي','ابا','ام','بن','بنت','ابنه') and w not in CM and w not in NAMEHEAD: return None
    toks=list(a[0]); j=a[1]; ap=[]; end=ws[j-1][2]
    while j<n:
        w=ws[j][0]
        sep=T[end:ws[j][1]]
        brk=bool(re.search(r'[.:؛"«»\n]',sep)); com=bool(re.search(r'[،,]',sep))
        if w in('بن','بنت','ابنه') and not brk:
            a=atom(j,w)
            if a is None: break
            toks+=a[0]; j=a[1]; end=ws[j-1][2]; continue
        # apposition
        if w in('يعني','وهو','هو','يعنون','يعنيان','واسمه','نسبه','اسمه') and not brk and j+1<n:
            k=j+1
            if ws[k][0] in('به',): k+=1
            r=None
            if k<n and ws[k][0] not in TR and ws[k][0] not in STOPNAME:
                r=name_at(ws,k,T) 
            if r and not r.get('rel'):
                ap.append(r['toks']); j=r['nx']; end=r['e']; ap+=r['ap']; continue
            break
        if brk: break
        if w in('ابو','ابي') and not com:
            a=atom(j,w)
            if a is None: break
            toks+=a[0]; j=a[1]; end=ws[j-1][2]; continue
        if w=='مولي' and j+1<n:
            a=atom(j+1,ws[j+1][0])
            if a is None: break
            toks+=[w]+a[0]; j=a[1]; end=ws[j-1][2]
            while j<n and ws[j][0]=='بن':
                a=atom(j,'بن'); 
                if a is None: break
                toks+=a[0]; j=a[1]; end=ws[j-1][2]
            continue
        if w.startswith('ال') and w in LAQV and w not in STOPNAME:
            toks.append(w); j+=1; end=ws[j-1][2]; continue
        if w in('صاحب',) and j+1<n and not com and ws[j+1][0].startswith('ال') and ws[j+1][0]!='النبي':
            toks+=[w,ws[j+1][0]]; j+=2; end=ws[j-1][2]; continue
        # kunya followed by ism : 'ابو بكر محمد بن'
        if toks[0] in('ابو','ابي','ابا') and not com and (w in NAMEHEAD and not w.startswith('ال') or w in CM) and w not in TR and w not in CONN and not any(t=='بن' for t in toks) and ((w in CM and j+2<n and ws[j+2][0]=='بن') or (j+1<n and (ws[j+1][0]=='بن' ))):
            a=atom(j,w)
            if a is None: break
            toks+=a[0]; j=a[1]; end=ws[j-1][2]; continue
        break
    return dict(rel=None,toks=toks,s=startch,e=end,nx=j,ap=ap)
def gap_ok(T,a,b): return not re.search(r'[.:؛\n]',T[a:b])
def skip(ws,i):
    """skip connectors & honorifics"""
    n=len(ws)
    while i<n:
        h=ishon(ws,i)
        if h: i+=h; continue
        if ws[i][0] in CONN: i+=1; continue
        break
    return i
LAFZ=re.compile(r'^ل|^ال')
def bridge(T,ws,i):
    """«(واللفظ لزهير) قالا: حدثنا»، «قال يحيى: أخبرنا. وقال الآخران: حدثنا»، «- وقد كان كبر - عن»: index of the verb that carries the chain on"""
    n=len(ws); k=i; last=None; steps=0
    if k<n:
        gap=T[ws[k-1][2]:ws[k][1]] if k else ''
        m=re.search(r'[-–(]\s*$',gap)
        if m and ws[k][0] not in('واللفظ','اللفظ','قال','وقال','ح','قالا','قالوا') and not istr(ws[k][0]):
            e=re.compile(r'[-–)]').search(T,ws[k][2],ws[k][2]+60)
            if e:
                z=k
                while z<n and ws[z][1]<e.end(): z+=1
                if z<n and istr(ws[z][0]) and ws[z][0] in('عن','حدثنا','اخبرنا','حدثني','اخبرني','ثنا','نا','انا','انبانا'): return z
    if k<n and k and re.match(r'^\s*[،,]\s*$',T[ws[k-1][2]:ws[k][1]]):
        r=name_at(ws,k,T)     # «أبو خيثمة، زهير بن حرب حدثنا»: the same man named again
        if r and r['toks'] and not r.get('rel') and r['nx']<n and istr(ws[r['nx']][0]): return r['nx']
    while k<n and steps<9:
        w=ws[k][0]; steps+=1
        if w=='ح': return None
        if istr(w) and w in('قرات',) and k+1<n and ws[k+1][0]=='علي': return k
        if istr(w):
            # a verb with nobody after it belongs to the remark itself
            if k+1<n and (ws[k+1][0] in('وقال','قال','واللفظ') ): last=k; k+=1; continue
            return k if w in('عن','حدثنا','اخبرنا','حدثني','اخبرني','ثنا','نا','انا','انبانا','سمعت') else None
        if w in('قالا','قالوا','قال','جميعا','كلاهما','كلهم','وكلهم','جميعهم','ثلاثتهم','كلهم'): 
            k+=1
            if w=='قال':
                r=name_at(ws,k,T)
                if r and r['toks'] and r['nx']<n and istr(ws[r['nx']][0]) and ws[r['nx']][0] not in('سمعت','سمع'): k=r['nx']
            continue
        if w in('وقال','وقالا'):
            k+=1
            if k<n and ws[k][0] in('الاخران','الاخرون','الاخر','الباقون','الاخرين'): k+=1; continue
            r=name_at(ws,k,T)
            if r and r['toks']: k=r['nx']; continue
            return None
        if w in('واللفظ','اللفظ','ولفظ','وهذا','والسياق'):
            k+=1
            if k<n and ws[k][0] in('لفظ','حديث','سياق','له'): k+=1
            if k<n and ws[k-1][0]=='له': continue
            if k<n and ws[k][0].startswith('ل') and not ws[k][0].startswith('لا '): k+=1
            elif k<n: k+=1
            while k<n and (ws[k][0] in('بن','ابي','ابو','بكر','شيبه','المثني','بشار','حجر','حرب','ايوب','سعيد','يحيي','ابراهيم','اسحاق','زهير','قتيبه','كريب','رافع','حميد','ابي') or ws[k-1][0] in('بن','ابي','لابي','لابن')): k+=1
            continue
        return None
    return None
def istr(w):
    if w in TR: return True
    if w.startswith('و') and w[1:] in TR and w[1:] not in('عن','انا','نا'): return True
    if w.startswith('ف') and w[1:] in('حدثنا','حدثني','اخبرني','سمعت'): return True
    return False
def parse(T,maxchains=14):
    """returns list of segments; segment = list of levels; level=list of mentions"""
    ws=words(T); n=len(ws); segs=[]; i=0; cur=None
    # find start: first transmission word within first 25 words
    def startpos(i):
        while i<n and not istr(ws[i][0]): i+=1
        return i
    i=startpos(0)
    if i>40: return segs
    if i>0:
        # taliq / no-formula start: "وقال الليث حدثني"
        r=None
        for k in range(0,min(i,3)):
            r=name_at(ws,k,T,allow_w=(ws[k][0][1:] in NAMEHEAD and ws[k][0] not in NAMEHEAD))
            if r and skip(ws,r['nx'])>=i: break
            r=None
        if r: cur=[[r]]; segs.append(cur)
    while i<n:
        w=ws[i][0]
        if w=='ح' :
            cur=None; i+=1; continue
        if istr(w):
            fresh = w.startswith('و') and w[1:] in TR and w not in TR
            j=i+1
            # double verbs 'سمعت ... يحدث عن'
            j0=j
            if w in('قرات','وقرات') and j<n and ws[j][0]=='علي': j+=1
            while j<n and ws[j][0] in('ان','انه','انها','غير','لنا','لي','من','عن','به','بها','ايضا') : j+=1
            lev=[]
            r=name_at(ws,j,T)
            while r:
                lev.append(r); k=r['nx']; h=ishon(ws,k)
                while h: k+=h; h=ishon(ws,k)
                r=None
                if k<n:
                    wk=ws[k][0]
                    if wk=='و' and k+1<n: r=name_at(ws,k+1,T)
                    elif wk.startswith('و') and len(wk)>2 and not istr(wk) and wk not in CONN and (wk[1:] in NAMEHEAD or wk[1:] in('ابو','ابي','عبد','عبيد','بن','ابا','ام')) and (wk[1:] not in STOPNAME or (wk[1:]=='علي' and k+1<n and ws[k+1][0]=='بن')) and wk[1:] not in CONN:
                        if not(wk in NAMEHEAD and wk[1:] not in('ابو','ابي','عبد','بن')): r=name_at(ws,k,T,allow_w=True)
                if r is None: break
            if not lev:
                # mubham?
                if cur is not None and j<n and ws[j][0] in('رجل','رجال','شيخ','من','بعض','امراه','غير','ناس','نفر','جار','رجلين'):
                    cur.append([dict(rel=None,toks=[],mub=True,s=ws[j][1],e=ws[j][2],nx=j+1,ap=[])]); 
                    i=j+1
                    # seek next transmission within 6 words
                    k=i
                    while k<n and k<i+6 and not istr(ws[k][0]): k+=1
                    if k<n and istr(ws[k][0]) and k<i+6: i=k; continue
                    break_=True
                else: break_=True
            else:
                if cur is None and segs and len(lev)==1 and segs[-1] and segs[-1][-1] and not fresh:
                    a=lev[0]['toks']
                    if a and any(a[:len(m['toks'])]==m['toks'] or m['toks'][:len(a)]==a for m in segs[-1][-1]) :
                        cur=segs[-1]; i=lev[-1]['nx']; cur[-1]=cur[-1]+[dict(lev[0],same=True)]; 
                        k=skip(ws,i)
                        if k<n and (istr(ws[k][0]) or ws[k][0]=='ح'): i=k; continue
                        i=nextchain(T,ws,k,segs)
                        if i is None: break
                        cur=None; continue
                if cur is None or (fresh and cur and w[1:]!='سمعت'):
                    cur=[]; segs.append(cur)
                cur.append(lev); i=lev[-1]['nx']; break_=False
            if break_:
                i=nextchain(T,ws,i+1,segs); 
                if i is None: break
                cur=None; continue
            # after name
            k=skip(ws,i)
            # 'ان ابا هريره' pattern
            if k<n and istr(ws[k][0]): i=k; continue
            if k<n and ws[k][0]=='ح': i=k; continue
            if k>i and ws[k-1][0] in('ان',) and k<n:
                r=name_at(ws,k,T)
                if r and r['toks'] and not r.get('rel'):
                    cur.append([r]); i=r['nx']; k=skip(ws,i)
                    if k<n and istr(ws[k][0]): i=k; continue
                    if k<n and ws[k][0]=='ح': i=k; continue
            b_=bridge(T,ws,i)
            if b_ is not None and b_>i-1 and b_<n: i=b_; continue
            i=nextchain(T,ws,k,segs)
            if i is None: break
            cur=None; continue
        i+=1
    return segs
def _after_end(T,ws,i):
    return True
def nextchain(T,ws,i,segs):
    """after the isnad ended look for a further chain: a 'ح' or 'وحدثنا/وحدثني/حدثنا' after sentence break"""
    n=len(ws)
    for k in range(i,n):
        w=ws[k][0]
        if w=='ح': return k
        if w in('وحدثنا','وحدثني','وحدثناه','وحدثنيه','واخبرنا','واخبرناه') : return k
        if w in('حدثنا','حدثناه','حدثني','اخبرنا') and k>0 and re.search(r'[\n.»"]',T[ws[k-1][2]:ws[k][1]]) : return k
    return None
if __name__=='__main__':
    from graph import DB
    d=DB(); setvocab(d)
    import random; random.seed(11)
    for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
        H=json.load(open(f'/home/claude/work/data/mishkat-data/books/{b}.json'))['hadiths']
        none=sum(not parse(h['arabic']) for h in H); print(b,len(H),'noparse',none)
        for h in random.sample(H,4):
            print(' #',h['idInBook'],DIA.sub('',h['arabic'])[:330].replace('\n',' / '))
            for s in parse(h['arabic']): print('    ',' -> '.join('&'.join((m['rel'] or '')+'«'+' '.join(m['toks'])+'»'+(''.join('{'+' '.join(a)+'}' for a in m['ap'])) for m in L) for L in s))
