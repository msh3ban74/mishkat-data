# -*- coding: utf-8 -*-
import re,json,pickle,collections,zlib,struct,sys
from graph import *
from tkparse import DIA
P_=pickle.load(open('tk2.pkl','rb')); E,tq=pickle.load(open('taq2.pkl','rb'))
d=DB(); EE,auth=pickle.load(open('edges.pkl','rb')) if 0 else ({},{})
import vit
s=vit.V(); d=s.d
res,_=pickle.load(open('res2.pkl','rb')); books=pickle.load(open('books.pkl','rb'))
used=collections.Counter(); men=collections.defaultdict(collections.Counter)
for b,L in res.items():
    for n,sgs in L:
        for sg in sgs:
            for lv in sg:
                for m in lv:
                    if m['id'] is not None:
                        used[m['id']]+=1
                        if m['toks'] and not m['rel']: men[m['id']][re.sub(r'\s+',' ',re.sub(r'[^\u0621-\u064a\s]','',DIA.sub('',books[b]['T'][n][m['s']:m['e']]))).strip()]+=1
byid={r[0]:no for no,r in tq.items()}; TE={e['no']:e for e in E}
CITY='مكة|المدينة|الكوفة|البصرة|بغداد|دمشق|الشام|مصر|واسط|الري|نيسابور|مرو|بلخ|سمرقند|بخارى|هراة|الرملة|بيت المقدس|عسقلان|قيسارية|حمص|حلب|الرقة|الموصل|حران|الجزيرة|الطائف|اليمن|صنعاء|عدن|اليمامة|البحرين|الأهواز|أصبهان|همذان|قزوين|جرجان|طبرستان|خراسان|سرخس|طوس|الإسكندرية|الفسطاط|إفريقية|القيروان|الأندلس|المصيصة|طرسوس|أنطاكية|الثغر|الثغور|المدائن|الأنبار|سامراء|سر من رأى|حلوان|تستر|الأبلة|عبادان|سجستان|كرمان|فارس|شيراز|أذربيجان|أرمينية|الربذة|ذي الحليفة|العقيق|وادي القرى|أيلة|فلسطين|الأردن|طبرية|صور|بيروت|قنسرين|دارا|نصيبين|الرها|ملطية|أطرابلس|تنيس|دمياط|السوس|كسكر|الحيرة|القادسية|نهاوند|مر الظهران|الجحفة|الأبواء|سرف|المزدلفة|منى|عرفات|ماخوان|نسا|أبيورد|ترمذ|كشمر|قومس|الدينور|المغرب|برقة|داريا|البلقاء|عمواس|مؤتة|قبرس|القسطنطينية|الحديثة|سلمية|جبلة|اللاذقية|الحجاز|العراق|عكا|غزة|النيل|فم الصلح|جندي سابور|الثغر'
CT=r'(?:%s)'%'|'.join(sorted({c for c in CITY.split('|')}|{c[2:] for c in CITY.split('|') if c.startswith('ال')},key=len,reverse=True))
FEM=set()
def cl(x):
    x=re.sub(r'\(\s*\d+(?:\s*/\s*\d+)?\s*\)','',x); x=re.sub(r'\[\s*\]|</?span[^>]*>|PageV\d+P\d+|#|~~|\bms\d+\b','',x); x=re.sub(r'\s+([،.؛:])',r'\1',x); x=re.sub(r'([،.])\1+',r'\1',x); return re.sub(r'\s+',' ',x).strip(' -–،')
def sents(p):
    hd=p['head'].split('. ',1); t=(hd[1] if len(hd)>1 else '')+'\n'+p['tail']
    return t
CUTX=re.compile(r'\n\s*\W*(?:ومن الأوهام|وللكوفيين شيخ|ولهم شيخ|•|\* \* \*|تمييز\b|من اسمه|باب )')
TR_OWN=re.compile(r'^(?:\(ح\)|وبه\s*:|و?أخبرنا|و?أنبأنا|و?حدثنا|و?أخبرتنا|قال: أ|و?رواه|و?رووه|و?روى له|و?روى البخاري|هكذا|كذا|و?قد كتبنا|و?وقع لنا|فوقع|و?أخرجه|و?أما حديث|و?روى عنه|وروينا)')
def opinions(p):
    t=CUTX.split('\n'+p['tail'])[0]
    out=[];
    for para in re.sub(r'(?<=[.])\s+(?=(?:وقال|وذكره|وحكى)\s[^:.]{2,70}[:.])','\n',t).split('\n'):
        if len(re.findall(r'\((?:[خمدتسق4ع]\s?){1,6}\)',para))>=2: continue
        para=cl(re.sub(r'^\s*#\s*','',para)).lstrip(' .،؛:')
        if re.search(r'(وقع لنا (?:بعلو|عاليا|بدلا)|هذا (?:إسناد|حديث) (?:صحيح|حسن)|وروى (?:له|لها) (?:البخاري|مسلم|أبو داود|الترمذي|النسائي|ابن ماجه|الجماعة))',para) and len(para)<400: continue
        if len(para)<8 or TR_OWN.match(para): continue
        if re.search(r'(أخبرنا|أنبأنا).{0,80}(أخبرنا|أنبأنا).{0,120}(أخبرنا|حدثنا)',para): continue
        m=re.match(r'^(?:و?(?:قال|ذكره|ذكر|حكى|زاد|سئل|روى)|ثم قال|قاله)\s*(?:أيضا)?\s*([^:"]{2,90}?)\s*:\s*(.+)$',para)
        if m and re.match(r'^و?(قال|زاد|ذكر|حكى|روى)',para) and len(m.group(2))>2: 
            out.append([m.group(1).strip(' ،'),m.group(2).strip()])
        else: out.append(['',para])
    # glue bare follow-ups to the former entry
    r=[];tot=0
    for a,b in out:
        if tot+len(b)>9000: break
        r.append([a,b]); tot+=len(b)
    return r
TIME={'سنه','في','يوم','ليله','اول','اخر','قديما','بعد','قبل','عام','ايام','زمن','رحمه','رضي','شهيدا','فجاه','غريبا','حاجا','غازيا','علي','بها','نحو','ايضا','بالطاعون','وهو','سلخ','غره','لعشر','من','مع','مقتل','بالسيف'}
def field_place(t,verb,q):
    own={q.ism}|q.kun; fem=q.fem
    out=[]
    for m in re.finditer(r'(?<![\u0621-\u064a])(?:و|ف)?(%s)(?![\u0621-\u064a])'%verb,t):
        v=m.group(1); pre=t[max(0,m.start()-16):m.start()]
        fv=v in('توفيت','ماتت')
        if fv!=fem and not(v in('مولده','ولدت')): continue
        if re.search(r'(أبوه|أبي|ابنه|أخوه|أمه|حتى|يوم|قبل|بعد|لما|حين|إذا|أن|منذ|الذي|كان|ليلة|سنة|أبي|أنه|إنه|من|أمي|امرأته|زوجته|أبوها|ممن|فيمن|كما|عمن|وقد|قد|فلما|ما|لا|لم|ولم|المنشأ،|الأصل،|جده|جده،|أبوه،|فيها)\s*$',pre): continue
        seg=re.split(r'[.،\n:]|وقال|قال ',t[m.end():m.end()+110])[0]
        for k in re.finditer(r'(?<![\u0621-\u064a])(?:ب|ب?أرض |في |بمدينة |في مدينة )((?:ال)?%s)(?![\u0621-\u064a])'%CT,seg):
            mid=seg[:k.start()]; w=norm(mid).split()
            if re.search(r'(أبوه|أخوه|ابنه|دفن|وكان|ثم|ولد|مات|توفي|قدم|خرج|نشأ|منشأ|نزل|سكن|وبقي|رجع|حدث|وفات|راجع|منصرف|طريق|يريد|ذاهب)',mid): break
            if w and w[0] not in TIME and w[0]!=q.ism and ' '.join(w[:2]) not in q.kun and ' '.join(w[:3]) not in q.kun: break
            pl=k.group(1)
            if pl in('منى','سرف','فارس','نسا','صور','جبلة','دارا','مر') and not re.match(r'^ب',k.group(0)): break
            x=[pl,cl(t[m.start():m.end()]+seg)]
            if all(y[0].replace('ال','')!=pl.replace('ال','') for y in out): out.append(x)
            break
    return out[:3]
def resid(t):
    out=[]
    for m in re.finditer(r'(?<![\u0621-\u064a])(?:و)?(نزيل|سكن|نزل|ساكن|استوطن|سكنوا|نزلوا)\s+((?:ال)?%s)(?![\u0621-\u064a])'%CT,t[:900]):
        v=m.group(2)
        if v not in out: out.append(v)
    return out[:4]
def kunya(h):
    o=[]
    h2=re.split(r'(?:أخو|والد|مولى|ابن أخي|ابن عم|خال|عم|جد|صاحب|زوج|امرأة|ابن بنت|راوية|خادم|كاتب)\s',h)[0]
    for m in re.finditer(r'(?<![\u0621-\u064a])(أبو(?=\s|يحيى|عبد|بكر|محمد|سعيد|سلمة)|أم(?=\s))\s?((?:عبد\s\S+|عبيد الله|\S+))(?=[\s،,.:]|$)',h2):
        pre=h2[max(0,m.start()-8):m.start()]
        if re.search(r'(بن|ابن|بنت|بني)\s*$',pre): continue
        k=m.group(1)+' '+m.group(2).strip('،.:,')
        if len(k.split()[-1])<2 or k in('أم ولد','أم بني','أم أبي') or k.endswith(']'): continue
        if k not in o: o.append(k)
    return o[:4]
NIS=re.compile(r'^(?:ثم )?(?:ال[\u0621-\u064a]{2,}(?:ي|ية))$')
NOTN={'الثقفي'}-{'الثقفي'}
def nisba(h):
    h=re.split(r'(?:أخو|والد|مولى|ابن أخي|ابن عم|خال |عم |جد |صاحب|زوج|امرأة|ابن بنت|راوية|قاضي|خادم|نزيل|له صحبة|كاتب)\s?',h)[0]
    o=[]
    for w in re.findall(r'[\u0621-\u064a]+',h):
        if NIS.match(w) and w not in o and w not in('الذي','التي','القاضي','الوصي','الولي','النبي','الثاني','المعالي','الزكي','التقي','الغازي','الداعي','الراوي','الأعرابي') : o.append(w)
    return o[:8]
def taq_rank(t):
    m=re.search(r'من (?:كبار |صغار |أوساط )?(?:ال)?(أولى|ثانية عشرة|ثانية|ثالثة|رابعة|خامسة|سادسة|سابعة|ثامنة|تاسعة|عاشرة|حادية عشرة|الثانية عشرة)',t)
    if m:
        pre='كبار ' if 'من كبار' in t[max(0,m.start()-1):m.end()] else 'صغار ' if 'من صغار' in t[max(0,m.start()-1):m.end()] else ''
        return ('من '+pre if pre else '')+'الطبقة '+('ال'+m.group(1) if not m.group(1).startswith('ال') else m.group(1))
    if re.search(r'رأس الطبقة (\S+)',t): return 'رأس الطبقة '+re.search(r'رأس الطبقة (\S+(?: عشرة)?)',t).group(1)
    return ''
SAH=re.compile(r'(?<![\u0621-\u064a])(صحابي|صحابية|له صحبة|لها صحبة|أم المؤمنين|صاحب رسول الله|صاحب النبي|له ول\S+ (?:ول\S+ )?صحبة|لها ول\S+ صحبة|من (?:\S+ )?(?:فضلاء|كبار|صغار|مشاهير|علماء|فقهاء|زهاد|نجباء|سادات) الصحابة|صحبه ولازمه|أمير المؤمنين (?:مشهور|أحد السابقين))')
NEG=re.compile(r'(مختلف في صحبته|لا تصح|لم تصح|ليست له صحبة|وهم من|قيل له صحبة|يقال له صحبة|(?<!له )ولأبيه صحبة|ولا صحبة|ليس له صحبة|في صحبته)')
def taqtxt(e):
    t=re.sub(r'\[حلقوم\]','',e['txt']); t=re.sub(r'(?<=\S) ابن (?=\S)',' بن ',t); return re.sub(r'\s+',' ',t).strip()
SIGN_=0
SIGN={'خ':'صحيح البخاري','م':'صحيح مسلم','د':'سنن أبي داود','ت':'جامع الترمذي','س':'سنن النسائي','ق':'سنن ابن ماجه','بخ':'الأدب المفرد','خت':'البخاري تعليقا','مق':'مقدمة مسلم','مد':'مراسيل أبي داود','تم':'شمائل الترمذي','سي':'عمل اليوم والليلة للنسائي','ر':'جزء القراءة للبخاري','عخ':'خلق أفعال العباد','كن':'مسند مالك للنسائي','قد':'القدر لأبي داود','فق':'تفسير ابن ماجه','صد':'فضائل الأنصار لأبي داود','ص':'خصائص علي للنسائي','عس':'مسند علي للنسائي','ل':'المسائل لأبي داود','خد':'الناسخ والمنسوخ لأبي داود'}
def booksof(sig):
    r=[]
    for x in sig:
        for y in {'ع':['خ','م','د','ت','س','ق'],'4':['د','ت','س','ق']}.get(x,[x]):
            if y in SIGN and SIGN[y] not in r: r.append(SIGN[y])
    return r
REL_=re.compile(r'^(أبيه|أبوه|أمه|جده|جدته|عمه|عمته|خاله|خالته|أخيه|أخوه|أخته|ابنه|ابنته|مولاه|زوجته|زوجها|ابن أخيه|ابن أخته|ابن عمه)\s')
BADB={1305}; BADD={95,1047}
def build():
    R={}; idset={p['id'] for p in d.P if p['id'] not in d.dead and (p['id'] in used or p['T'] or p['S'] or p['id'] in byid)}
    def links(pid,side,L):
        o=[]; EM=s.T[pid] if side=='T' else s.S[pid]; bn=collections.defaultdict(list)
        for q,e in EM.items():
            for n in e['n']: bn[n].append((q,e['amb']))
        for n,sg,full in L:
            nm=re.sub(r'^(?:عن|وعن|و)\s','',cl(n)); nm=re.sub(r'\s*(?:[خمدتسق4ع]|سي|بخ|قد|مد)\)$|[()\[\]]','',nm).strip()
            if len(nm)<3 or re.match(r'^(النبي|رسول الله|غيره|غيرهم|قيل|هو |هي |وهو|الجماعة$|جماعة|آخرون|يقال)',nm): continue
            x=[q for q,a in bn.get(n,[]) if not a]
            o.append([nm,x[0] if len(x)==1 else -1])
        c=collections.defaultdict(set)
        for nm,j in o:
            if j>=0: c[j].add(norm(nm))
        for z in o:
            if z[1]>=0 and len(c[z[1]])>1: z[1]=-1
        return o
    for i in sorted(idset):
        p=d.P[i]
        cutm=re.search(r'\n\s*#?\s*(?:\(\s*\d{4}\s*-\s*\)\s*(?:[\u0621-\u064a4]{1,3}\s+){1,6}|[تد]\s*): [\u0621-\u064a]','\n'+p['tail']) or re.search(r'\n\s*#?\s*(?:\(\s*\d{4}\s*-\s*\)[^:\n]{1,20}|[تد])\s*:\s*[\u0621-\u064a]','\n'+p['tail'])
        if cutm:
            cutt='\n'+p['tail']; p['tail']=cutt[:cutm.start()]; print('CUT',i,p['name'][:30],len(p['T']),len(p['S']),used[i],norm(p['T'][0][2])[:60] if p['T'] else '')

        if p.get('ed')=='tt':
            tl=re.split(r'##? ?\||\s\d{1,4}\s*[-ـ]?\s*"|\s\d{1,4}\s*-\s',p['tail'])[0]; p['tail']=re.sub(r'(?<=[\u0621-\u064a])\d(?!\d)','',tl); p['head']=re.sub(r'(?<=[\u0621-\u064a])\d(?!\d)','',p['head'])
        if re.search(r'(^|\s)(بنت|ابنة|زوج النبي|أم المؤمنين)\s',cl(p['head'])[:60]) or re.match(r'^أم\s',cl(p['head'])): d.Q[i].fem=True
        else: d.Q[i].fem=False
        no=byid.get(i); e=TE.get(no) if no is not None else None
        tk = p['num'] is not None or (p.get('ed') is None)
        t=taqtxt(e) if e else ''
        h=cl(p['head'])
        name=cl(p['name']) if p.get('ed')!='taqrib' and p.get('ed')!='tt' else cl(re.sub(r' ابن ',' بن ',p['name']))
        name=re.sub(r'^(?:تمييز|وهم)\W*','',name); name=re.sub(r'^(?:(?:[خمدتسقعزصن4]|سن|سي|بخ|قد|خت|مق|مد|تم|فق|كن|عس|صد|خد)[\s\d]*){1,8}:\s*','',name); name=re.sub(r'^(?:و?لهم شيخ آخر يقال له|و?من الأوهام|و?لهم)\s*:?\s*','',name); name=re.split(r'(?:،|\s)(?:له صحبة|وهو والد|روى عن|أخو |والد )',name)[0].strip(' ،-')
        name=re.sub(r'^\W*(?:[\u0621-\u064a]{1,3}[\s\d()-]+){0,6}?[\u0621-\u064a]{0,3}\d*\s*[\):][\s:)\-]*(?:زدت:\s*)?(?=[\u0621-\u064a]{2})','',name)
        if len(name)<3: name=re.split(r'(?:، )?(?:أخو |والد |ووالد )',cl(re.sub(r'^\W*تمييز\W*','',p['head'])))[0].strip(' ،')
        name=re.sub(r'^و?أما:?\s*','',name); name=re.split(r':\s*(?=سمعت|نهى|قال|رأيت)',name)[0]
        name=re.sub(r'\s*\([خمدتسقعبلرصيكنف4\s]{1,8}\)','',name); name=re.sub(r'^([\u0621-\u064a]+(?:\s[\u0621-\u064a]+)?):\s',r'\1 ',name)
        nm1=re.split(r'\.\s',h)[0]
        full=sents(p); body=h+'\n'+re.sub(r'\(\s*\d+\s*\)','',CUTX.split('\n'+p['tail'])[0])
        k=kunya(nm1) or (kunya(t[:160]) if e else [])
        if e:
            for z in kunya(t[:200])+[('أبو '+q) for q in re.findall(r'(?:يكنى|ويكنى|كنيته|وكنيته)\s+أبا?و?\s+((?:عبد\s)?\S+)',t)]:
                if z not in k and len(k)<4 and (not k or 'كن' in t): k.append(z)
        ns=nisba(nm1) or (nisba(t.split(' ثقة')[0][:160]) if e else [])
        # fame: explicit statements only, otherwise the form he is usually cited by
        fame=[]
        for m in re.finditer(r'(?:المعروف|يعرف|الملقب|ولقبه|لقبه|يلقب|المشهور)\s*:?\s*(ب?(?:ابن |أبي |ال)?[^\s،,.:()]{2,14})',nm1+' ، '+t):
            v=m.group(1); 
            if v in('بذلك','بها','به','بكنيته','بالطلب','بالعلم','بالرواية','من','في') or len(v)<3: continue
            if v.startswith('بابن') or v.startswith('بأبي') or v.startswith('بال') : v=v[1:]
            elif v.startswith('ب') and m.group(0).split()[0] in('المعروف','يعرف','الملقب','يلقب','المشهور'): v=v[1:]
            if v not in fame: fame.append(v)
        cited=[x for x,c in men[i].most_common(3) if c>=3]
        sah=bool(e and SAH.search(t) and not NEG.search(t)) or bool(not e and re.search(r'له صحبة|صاحب رسول الله|صاحب النبي|لها صحبة|أم المؤمنين',h[:400]) and not NEG.search(h))
        rk=taq_rank(t) if e else ''
        if not sah and not rk and re.search(r'(خادم رسول الله|خادم النبي|زوج النبي|زوج رسول الله|أم المؤمنين|أمير المؤمنين|الخلفاء الراشدين|شهد بدرا|شهد أحدا|شهد الخندق|صاحب رسول الله|صاحب النبي|حب رسول الله|ابن عم رسول الله|ابن عم النبي|سبط رسول الله|العشرة|السابقين|من مسلمة الفتح|أسلم|بايع)',t+' '+h[:500]) and not NEG.search(t): sah=True
        res_=[]
        for v in resid(nm1+' . '+h)+resid(t): 
            if v not in res_: res_.append(v)
        bp=field_place(body,'ولد|مولده|ولدت',d.Q[i]); dp=field_place(body,'مات|توفي|توفيت|ماتت|قتل|استشهد',d.Q[i])
        dm=re.search(r'(?<![\u0621-\u064a])((?:مات|ماتت|استشهد|قتل|توفي)(?:\s\S+){1,16})',t) if e else None
        death=''
        if dm:
            death=re.split(r'\s(?:وله|ولها|روى|أخرج|قال|وهم|ووهم)\s',dm.group(1))[0]
        cen=''
        if death and rk:
            o=['أولى','ثانية','ثالثة','رابعة','خامسة','سادسة','سابعة','ثامنة','تاسعة','عاشرة','حادية عشرة','ثانية عشرة']
            w=re.sub(r'.*الطبقة ال','',rk); n_=o.index(w)+1 if w in o else 0
            if n_ and not re.search(r'مائة|مئة|مائتين|مئتين|ومائ|ثلاثمائة',death): cen='قبل المئة' if n_<=2 else 'بعد المئة' if n_<=8 else 'بعد المئتين'
        op=opinions(p) if p.get('ed')!='taqrib' else []
        src=[]
        if p.get('ed') is None or p.get('ed')=='JK':
            pg=p.get('pg'); mm=re.match(r'PageV(\d+)P(\d+)',pg or '')
            src.append('تهذيب الكمال في أسماء الرجال، للمزي'+(f' — ج{int(mm.group(1))} ص{int(mm.group(2))}' if mm and int(mm.group(1)) else ''))
        elif p.get('ed')=='tt': src.append('تهذيب التهذيب، لابن حجر العسقلاني')
        if e: src.append(f'تقريب التهذيب، لابن حجر العسقلاني — رقم {int(no)}')
        R[i]=dict(id=i,name=name.strip(' ()'),kunya=k,nisba=ns,fame=fame[:4],cited=cited,sahabi=sah,rank=rk,resid=res_,birth=bp if i not in BADB else [],deathp=dp if i not in BADD else [],death=death,cen=cen,taqrib=t,books=booksof(p['sig'] or (e['sig'] if e else [])),op=op,T=links(i,'T',p['T']),S=links(i,'S',p['S']),src=src)
    return R
if __name__=='__main__':
    R=build(); print(len(R)); c=collections.Counter()
    for r in R.values():
        for k in('kunya','nisba','fame','cited','rank','resid','birth','deathp','death','taqrib','op','T','S','sahabi'): c[k]+=bool(r[k])
    print(c); pickle.dump(R,open('rijal.pkl','wb'))
    import random; random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 4)
    w=[i for i,_ in used.most_common(400)]
    for i in [2567,565]+random.sample(w,7)+random.sample(sorted(R),5):
        r=R.get(i); 
        if r: x=dict(r); x['op']=[[a,b[:90]] for a,b in r['op'][:5]]+[len(r['op'])]; x['T']=r['T'][:3]; x['S']=r['S'][:3]; print(json.dumps(x,ensure_ascii=False)); print()
    print('birth samples',[(R[i]['name'][:25],R[i]['birth']) for i in R if R[i]['birth']][:25]); print('death samples',[(R[i]['name'][:25],R[i]['deathp']) for i in R if R[i]['deathp']][::30][:30])
