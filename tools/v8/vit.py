# -*- coding: utf-8 -*-
import pickle,json,collections,re,sys
import solve as SO
from solve import *
LW={4:3.0,3:2.5,2:1.2,1:0.6,0:-2.0}
MARGIN=1.5
# الأسماء التي ينصرف إطلاقها إلى مشهور واحد باصطلاح أهل الحديث: (mention) -> heading prefix of the person
DEF_={ 'الزهري':'محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب','بن شهاب':'محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب','مالك':'مالك بن انس بن مالك بن ابي عامر','نافع':'نافع مولي عبد الله بن عمر',
'ابو هريره':'ابو هريره الدوسي','عايشه':'عايشه بنت ابي بكر','انس':'انس بن مالك بن النضر','انس بن مالك':'انس بن مالك بن النضر','ابو سعيد الخدري':'سعد بن مالك بن سنان','ابو سعيد':'سعد بن مالك بن سنان','ام سلمه':'هند بنت ابي اميه','بن عمر':'عبد الله بن عمر بن الخطاب القرشي العدوي ابو عبد الرحمن','بن عباس':'عبد الله بن عباس بن عبد المطلب','بن مسعود':'عبد الله بن مسعود بن غافل','بن عمرو':'عبد الله بن عمرو بن العاص','عبد الله بن عمرو':'عبد الله بن عمرو بن العاص','عبد الله بن عمر':'عبد الله بن عمر بن الخطاب القرشي العدوي ابو عبد الرحمن',
'شعبه':'شعبه بن الحجاج','الاوزاعي':'عبد الرحمن بن عمرو بن ابي عمرو','عمر بن الخطاب':'عمر بن الخطاب بن نفيل','عمر':'عمر بن الخطاب بن نفيل','جابر':'جابر بن عبد الله بن عمرو بن حرام','جابر بن عبد الله':'جابر بن عبد الله بن عمرو بن حرام','علي':'علي بن ابي طالب','عثمان':'عثمان بن عفان','سمره':'سمره بن جندب','حذيفه':'حذيفه بن اليمان','ابو موسي':'عبد الله بن قيس بن سليم','ابو ذر':'ابو ذر الغفاري','ابو قتاده':'ابو قتاده الانصاري','ابو بكر':'عبد الله بن عثمان وهو ابو قحافه','ابو بكر الصديق':'عبد الله بن عثمان وهو ابو قحافه','ابو مسعود الانصاري':'عقبه بن عمرو','ابو مسعود البدري':'عقبه بن عمرو','ام حبيبه':'رمله بنت ابي سفيان','حفصه':'حفصه بنت عمر','ميمونه':'ميمونه بنت الحارث','معاذ':'معاذ بن جبل','معاذ بن جبل':'معاذ بن جبل','ابو الدرداء':'عويمر','ابو امامه':'صدي بن عجلان','ابو بكره':'نفيع بن الحارث بن كلده','ابو ايوب':'خالد بن زيد بن كليب','الليث':'ليث بن سعد','الليث بن سعد':'ليث بن سعد','الاعمش':'سليمان بن مهران الاسدي','قتاده':'قتاده بن دعامه','احمد بن حنبل':'احمد بن محمد بن حنبل','ابو مسعود':'عقبه بن عمرو','البراء':'البراء بن عازب','البراء بن عازب':'البراء بن عازب','سعد بن ابي وقاص':'سعد بن ابي وقاص','عايشه ام المومنين':'عايشه بنت ابي بكر'}
DEF_.update({'ابو معاويه':'محمد بن خازم','ايوب':'ايوب بن ابي تميمه','الحسن':'الحسن بن ابي الحسن','عبيد الله بن سعيد':'عبيد الله بن سعيد بن يحيي','عكرمه':'عكرمه القرشي الهاشمي','ابو الهيثم':'سليمان بن عمرو بن عبد','ابو قلابه':'عبد الله بن زيد بن عمرو','بن ابي مريم':'سعيد بن الحكم بن محمد','ابو الطفيل':'عامر بن واثله','عبد الله بن محمد النفيلي':'عبد الله بن محمد بن علي بن نفيل','النفيلي':'عبد الله بن محمد بن علي بن نفيل','هناد':'هناد بن السري بن مصعب','هناد بن السري':'هناد بن السري بن مصعب','بن نمير':None,'خالد الحذاء':'خالد بن مهران','ابو عمران الجوني':'عبد الملك بن حبيب','بن سيرين':'محمد بن سيرين','بن جريج':'عبد الملك بن عبد العزيز بن جريج'})
DEF_={k:x for k,x in DEF_.items() if x}
NOT_SHAYKH={'الحسن','ايوب','عكرمه'}
# قواعد تمييز المهمل بالسياق (ابن الصلاح، النوع الرابع والخمسون؛ والمزي)
KUFA={'شقيق','ابو وايل','علقمه','الاسود','مسروق','زر','عبيده','زيد بن وهب','عبد الرحمن بن يزيد','مره','ابو الاحوص','ابو عبيده','شقيق بن سلمه','علقمه بن قيس','الاسود بن يزيد','زر بن حبيش','ابو عمرو الشيباني','عبيده السلماني','ابو عبد الرحمن السلمي','الربيع بن خثيم'}
CTXT={'numayr':'محمد بن عبد الله بن نمير','im':'عبد الله بن مسعود بن غافل','iu':'عبد الله بن عمر بن الخطاب القرشي العدوي ابو عبد الرحمن','mub':'عبد الله بن المبارك','thab':'ثابت بن اسلم','utba':'عبيد الله بن عبد الله بن عتبه','nakh':'ابراهيم بن يزيد بن قيس','ata':'عطاء بن ابي رباح','umari':'عبيد الله بن عمر بن حفص','hz':'حماد بن زيد بن درهم','hs':'حماد بن سلمه بن دينار','tay':'سليمان بن داود بن الجارود','lay':'يحيي بن يحيي بن كثير'}
def ctx(nm,p,x,first,last,book):
    if nm=='عبد الله':
        if last and p&KUFA: return 'im'
        if last and p&{'نافع','سالم','عبد الله بن دينار'}: return 'iu'
        if p&{'عبدان','محمد بن مقاتل','بن مقاتل','سويد بن نصر','سويد','حبان','حبان بن موسي','بشر بن محمد','احمد بن محمد','محمد بن مقاتل ابو الحسن','معاذ بن اسد'} and not last: return 'mub'
    if nm=='ثابت' and x&{'انس','انس بن مالك'}: return 'thab'
    if nm=='عبيد الله بن عبد الله' and p&{'الزهري','بن شهاب'}: return 'utba'
    if nm=='عبيد الله' and p&{'الزهري','بن شهاب'}: return 'utba'
    if nm=='ابراهيم' and p&{'الاعمش','منصور','الحكم','مغيره','حماد'} and 'REL' not in x: return 'nakh'
    if nm=='عطاء' and p&{'بن جريج'}: return 'ata'
    if nm=='عبيد الله' and x&{'نافع'}: return 'umari'
    if nm=='حماد':
        if p&{'سليمان بن حرب','ابو النعمان','عارم','مسدد','قتيبه','ابو الربيع','ابو الربيع الزهراني'}: return 'hz'
        if p&{'موسي بن اسماعيل','حجاج بن منهال','حجاج','عفان','هدبه بن خالد'}: return 'hs'
    if nm=='ابو داود' and x&{'شعبه','هشام','همام','حماد بن سلمه','هشام الدستوايي'}: return 'tay'
    if nm=='بن نمير' and first: return 'numayr'
    if book=='malik' and first and nm in('يحيي','يحيي بن يحيي','يحيي بن يحيي الليثي'): return 'lay'
COMP_ONLY={'عمر','علي','عثمان','ابو بكر','جابر','سمره','حذيفه','حفصه','ميمونه','معاذ','ابو موسي','ابو سعيد','ابو قتاده','ابو مسعود','ابو امامه','ابو ايوب','ابو بكره','ابو ذر'}
class V(Solver):
    def lay_edge(s):
        a,b=s.ctxid.get('lay'),s.defid['مالك']
        if a:
            e=dict(sig={'ع'},ev={'Tr','Sr'},amb=False,n={'مالك بن أنس'}); s.E[(a,b)]=e; s.T[a][b]=e; s.S[b][a]=e
    def __init__(s):
        super().__init__(); s.lay_edge()
    def names(s):
        d=s.d; s.defid={}
        heads=[(p['id'],norm(re.sub(r'#|\(.*?\)',' ',p['head']))) for p in d.P if p['id'] not in d.dead]
        for k,h in DEF_.items():
            c=[i for i,x in heads if re.sub(r'^\W+','',x).startswith(h)]
            if len(c)!=1:
                c2=[i for i in c if len(d.P[i]['S'])==max(len(d.P[j]['S']) for j in c)] if c else []
                if len(c2)!=1: print('DEF?',k,h,[(i,d.P[i]['name'][:50]) for i in c][:5]); continue
                c=c2
            s.defid[k]=c[0]
        s.ctxid={}
        for k,h in CTXT.items():
            c=[i for i,x in heads if re.sub(r'^\W*(تمييز )?','',x).startswith(h)]
            if len(c)>1: c=[max(c,key=lambda i:len(d.P[i]['S'])+len(d.P[i]['T']))]
            if c: s.ctxid[k]=c[0]
            else: print('CTX?',k,h)
        s.extra={}
        for k,h in EXTRA.items():
            c=[i for i,x in heads if x.startswith(h)]
            if len(c)==1: s.extra[k]=c[0]
            else: print('EXTRA?',k,h,[(i,d.P[i]['name'][:60]) for i in c][:4])
    def emis(s,m,prevdom):
        """log-ish emission dict"""
        if m.get('mub'): return None
        book=s.book
        if m['rel'] and m['rel'] in REV:
            c={};R=REV[m['rel']]
            for a in (prevdom or {}):
                fa=s.d.Q[a].fa
                for b in s.relT[a].get(R,()):
                    if R!='ابيه' or not fa or s.d.Q[b].ism==fa[0] or fa[0] in s.d.Q[b].kun or fa[0].startswith('ابو'): c[b]=max(c.get(b,-9),0)
                if R in('ابيه','جده'):
                    ix=0 if R=='ابيه' else 1
                    if len(fa)>ix:
                        for b in s.T[a]:
                            q=s.d.Q[b]
                            if (q.ism==fa[ix] or fa[ix] in q.kun) and (len(fa)<ix+2 or not q.fa or q.fa[0]==fa[ix+1]): c[b]=max(c.get(b,-9),-.3)
            if m['toks']:
                cc=s.d.cands(' '.join(m['toks']))
                k={i:v for i,v in c.items() if i in cc}
                if k: return k
                if cc: 
                    t=max(cc.values()); return {i:(v-t)*.7 for i,v in cc.items() if v>=t-3}
            # relation to a specific earlier narrator: pairs only valid with parent
            return c
        c=s.men_c(m,book); nm=' '.join(m['toks']); nm=re.sub(r'^(ابي|ابا) ','ابو ',nm)
        if nm in s.extra: c[s.extra[nm]]=max(list(c.values())+[6])
        if not c: return {}
        t=max(c.values()); m['cmax']=t; r={i:(v-t)*(.7 if t-v<2 else 1.3) for i,v in c.items() if v>=t-4}; m['em']=r
        dd=s.defid.get(nm)
        cx=s.ctxid.get(m.get('cx'))
        if cx is not None: r[cx]=max(r.get(cx,0),0)+2.6; m['def']=True
        elif dd is not None and (nm not in COMP_ONLY or m.get('last')) and not(nm in NOT_SHAYKH and m.get('first')):
            r[dd]=max(r.get(dd,0),0)+2.6; m['def']=True
        return r
    def weak(s,m):
        # النسبة إلى الجد مع وجود من ينتسب إلى الأب مباشرة: لا تُقبل بلا دليل
        if m.get('def') or not m['toks']: return False
        nm=re.sub(r'^(ابي|ابا) ','ابو ',' '.join(m['toks']))
        if m['id'] in s.d.alias.get(nm,()) or nm in s.extra: return False
        es=[(t,v) for t,v in elems(' '.join(m['toks']),True)]
        for a in m['ap']: es+=elems(' '.join(a),True)
        q=s.d.Q[m['id']]
        tps=[t for t,_ in es]
        if 'I' in tps and 'B' in tps and tps.index('B')>tps.index('I'):
            f=es[tps.index('B')][1]; i=es[tps.index('I')][1]
            if q.ism==i and q.fa and q.fa[0]!=f and f not in q.kun:
                # somebody else has it as the direct father?
                for j in s.d.ix.get(f,()):
                    o=s.d.Q[j]
                    if o.ism==i and o.fa and o.fa[0]==f: return True
        # nisba contradiction
        miss=[v for t,v in es if t=='L' and v not in q.all and v not in q.oth]
        if miss:
            for j in m.get('em') or {}:
                o=s.d.Q[j]
                if j!=m['id'] and all(v in o.all for v in miss): return True
        return False
    def relpair(s,a,b,rel):
        R=REV.get(rel); 
        fa=s.d.Q[a].fa; q=s.d.Q[b]
        if b in s.relT[a].get(R,()) and (R!='ابيه' or not fa or q.ism==fa[0] or fa[0] in q.kun or fa[0].startswith('ابو')): return True
        ix={'ابيه':0,'جده':1}.get(R)
        if ix is None or len(fa)<=ix: return False
        return (q.ism==fa[ix] or fa[ix] in q.kun) and (len(fa)<ix+2 or not q.fa or q.fa[0]==fa[ix+1])
    def chain(s,ms,book):
        """ms list of mentions; returns list of near-optimal sets [(dict id->best total score)] and details"""
        n=len(ms); D=[]
        for i,m in enumerate(ms):
            e=s.emis(m,D[i-1] if i else None)
            if e and len(e)>600: e=dict(sorted(e.items(),key=lambda z:-z[1])[:600])
            D.append(e)
        # split at None/empty nodes
        out=[None]*n; i=0
        while i<n:
            if not D[i]: i+=1; continue
            j=i
            while j+1<n and D[j+1]: j+=1
            s._vit(ms,D,i,j,book,out); i=j+1
        return out
    def _vit(s,ms,D,i,j,book,out):
        F=[None]*(j-i+1);B=[None]*(j-i+1)
        f={}
        for a,e in D[i].items():
            x=e
            if i==0 and book in ED.SB: x+= 2.0 if book in s.auth.get(a,()) else -1.5
            f[a]=x
        F[0]=f
        for k in range(i+1,j+1):
            g={};prev=F[k-1-i]; rel=ms[k]['rel'] if not ms[k]['toks'] else None
            bp=max(prev.values())+LW[0]
            for b,e in D[k].items():
                best=-99 if rel else bp
                S=s.S[b]
                it=S if len(S)<len(prev) else prev
                for a in it:
                    if a in prev and a in S and a!=b:
                        if rel and not s.relpair(a,b,rel): continue
                        v=prev[a]+LW[s.link(a,b,book)]
                        if v>best: best=v
                if rel and best==-99:
                    for a in prev:
                        if s.relpair(a,b,rel): best=max(best,prev[a]-.5)
                g[b]=best+e
            F[k-i]=g
        b={a:0.0 for a in D[j]}; B[j-i]=b
        for k in range(j-1,i-1,-1):
            nx=B[k+1-i]; en=D[k+1]; rel=ms[k+1]['rel'] if not ms[k+1]['toks'] else None
            tot={x:nx[x]+en[x] for x in nx}; bp=max(tot.values())+LW[0]; g={}
            for a in D[k]:
                best=-99 if rel else bp
                T=s.T[a]; it=T if len(T)<len(tot) else tot
                for x in it:
                    if x in tot and x in T and a!=x:
                        if rel and not s.relpair(a,x,rel): continue
                        v=tot[x]+LW[s.link(a,x,book)]
                        if v>best: best=v
                if rel and best==-99:
                    for x in tot:
                        if s.relpair(a,x,rel): best=max(best,tot[x]-.5)
                g[a]=best
            B[k-i]=g
        for k in range(i,j+1):
            out[k]={a:F[k-i][a]+B[k-i][a] for a in D[k] if F[k-i][a]>-50 and B[k-i][a]>-50}
    def run(s,seg,book):
        s.book=book
        mx=max(len(l) for l in seg)
        for lv in seg:
            for m in lv: m['res']=None; m['last']=False
        for m in seg[-1]: m['last']=True
        for m in seg[0]: m['first']=True
        nn=lambda m: 'REL' if (m['rel'] and not m['toks']) else re.sub(r'^(ابي|ابا) ','ابو ',' '.join(m['toks']))
        for k,lv in enumerate(seg):
            p={nn(m) for m in seg[k-1]} if k else set(); x={nn(m) for m in seg[k+1]} if k+1<len(seg) else set()
            for m in lv: m['cx']=ctx(nn(m),p,x,k==0,k==len(seg)-1,book)
        for j in range(mx):
            ms=[l[min(j,len(l)-1)] for l in seg]
            o=s.chain(ms,book)
            for k,(m,r) in enumerate(zip(ms,o)):
                if r is None or not r: continue
                t=max(r.values()); near={a:v-t for a,v in r.items() if v>=t-MARGIN}
                if m['res'] is None: m['res']=near
                else:
                    it={a:min(v,m['res'][a]) for a,v in near.items() if a in m['res']}
                    m['res']=it or {**near,**m['res']}
        for k,lv in enumerate(seg):
            for m in lv:
                r=m['res']; m['id']=next(iter(r)) if r and len(r)==1 else None
                m['dom']=r
                if m['id'] is not None and s.weak(m): m['weak']=True; m['id']=None
        for k,lv in enumerate(seg):
            for m in lv:
                m['lt']=m['rt']=0
                if m['id'] is None: continue
                if k==0: m['lt']=4 if book in s.auth.get(m['id'],()) else 0
                else: m['lt']=max([s.link(p['id'],m['id'],book) for p in seg[k-1] if p['id'] is not None] or [0])
                if k+1<len(seg): m['rt']=max([s.link(m['id'],p['id'],book) for p in seg[k+1] if p['id'] is not None] or [0])
        return seg
EXTRA={'محمد بن الحنفيه':'محمد بن علي بن ابي طالب','بن الحنفيه':'محمد بن علي بن ابي طالب','حجاج بن الشاعر':'حجاج بن يوسف بن حجاج الثقفي','اسماعيل بن عليه':'اسماعيل بن ابراهيم بن مقسم','زينب بنت ام سلمه':'زينب بنت ابي سلمه','زينب ابنه ام سلمه':'زينب بنت ابي سلمه','ابو بشر بكر بن خلف':'بكر بن خلف','عبيد الله بن عبد الله بن عتبه بن مسعود':'عبيد الله بن عبد الله بن عتبه','عبيد الله بن عبد الله بن عتبه':'عبيد الله بن عبد الله بن عتبه','سهل بن ابي سهل':'سهل بن زنجله','اشعث بن سليم':'اشعث بن ابي الشعثاء','الاشعث بن سليم':'اشعث بن ابي الشعثاء','حميد الطويل':'حميد بن ابي حميد الطويل','عبد الله بن بحينه':'عبد الله بن مالك بن القشب','عبد الله بن مالك بن بحينه':'عبد الله بن مالك بن القشب','يوسف بن الماجشون':'يوسف بن يعقوب بن ابي سلمه'}
if __name__=='__main__':
    import time
    s=V(); t0=time.time(); tot=collections.Counter(); res={}; amb=collections.Counter(); emp=collections.Counter()
    for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
        H=json.load(open(f'/home/claude/work/data/mishkat-data/books/{b}.json'))['hadiths']; res[b]=[]
        for h in H:
            segs=IS.parse(h['arabic'])
            for sg in segs:
                s.run(sg,b)
                for lv in sg:
                    for m in lv:
                        if m.get('mub'): tot[b,'mub']+=1; continue
                        k='id' if m['id'] is not None else ('amb' if m['dom'] else 'none'); tot[b,k]+=1
                        nm=(m['rel'] or '')+' '+' '.join(m['toks'])
                        if k=='id': tot[b,'L%d'%((m['lt']>=3)+(m['rt']>=3))]+=1
                        if k=='amb': amb[nm]+=1
                        if k=='none': emp[nm]+=1
            res[b].append((h['idInBook'],segs))
        print(b,{k[1]:v for k,v in tot.items() if k[0]==b},int(time.time()-t0))
    print(amb.most_common(80)); print(emp.most_common(60))
    for R in res.values():
        for _,sgs in R:
            for sg in sgs:
                for lv in sg:
                    for m in lv: m.pop('res',None); m.pop('em',None)
    pickle.dump(res,open('res.pkl','wb'))
