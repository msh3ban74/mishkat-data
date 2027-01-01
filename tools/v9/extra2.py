import pickle,json,collections,re,random
from extra_f import *
from vit import *
R=pickle.load(open('rijal.pkl','rb'))
X={}; PRN={}
def mkpn(P,m):
    o={}
    for p in P: o.setdefault(p['num'],p)
    for i,_ in m.values(): o[P[i]['num']]=P[i]
    return o
# Riyad
H,order,P,m,d=pickle.load(open('riyad.pkl','rb')); num={k:P[v[0]]['num'] for k,v in m.items()}; used=set(num.values())
pos={k:i for i,k in enumerate(order)}
for k in order:
    if k in num: continue
    i=pos[k]; a=next((num[q]-(pos[q]-i) for q in order[max(0,i-3):i][::-1] if q in num),None); b=next((num[q]-(pos[q]-i) for q in order[i+1:i+4] if q in num),None)
    c=[x for x in (a,b) if x and x not in used]
    print('riyad place',k,a,b); 
    if not c: c=[min((p['num'] for p in P if p['num'] not in used),key=lambda z:abs(z-(a or b)))]; print('   ->',c[0],norm(H[k])[:120],'|',norm(next(p['t'] for p in P if p['num']==c[0]))[:120])
    num[k]=c[0]; used.add(c[0])
pn=mkpn(P,m); KT=lambda s: re.sub(r'^\(?\d*\)?\s*-?\s*','',s).strip(' .') 
nums=sorted(num.values()); inv={v:k for k,v in num.items()}
X['riyad']=dict(nums=nums,T={n:H[inv[n]] for n in nums},kb={n:(KT(pn[n]['kit']) or 'كتاب المقدمات',KT(pn[n]['bab'])) for n in nums},old=num)
def fill(nm,x,P):
    T=x['T']; add=0; nums=sorted(T); lo,hi=nums[0],P[-1]['num']; seen=set()
    for i,p in enumerate(P):
        n=p['num']
        if n in T or n in seen: continue
        seen.add(n); t=clean(re.sub(r'(?<=[ةىء])(?=رض[يى])',' ',re.split(r'_{4,}|\[قال الشيخ|\[تعليق',re.sub(r'\(¬?\d+\)|¬|\[ص: ?\d+\]','',p['t']))[0]))
        t=re.sub(r'^(?:\[\d+\]|\s|\((?:متفق عليه|صحيح|حسن|ضعيف|موضوع|لم ?تتم دراسته|إسناده|ضعيف جدا|منكر|لا أصل له|جيد|شاذ|باطل)[^()]{0,40}\))+','',t)
        a=sh(t)
        if len(a)<4: continue
        nb=[q for q in (max([z for z in T if z<n],default=None),min([z for z in T if z>n],default=None)) if q]
        if any(len(a&sh(T[q]))/len(a)>.5 for q in nb): continue
        T[n]=t; x['kb'][n]=(KT(p['kit']) or x['kb'][nb[0]][0],KT(p['bab'])); add+=1
    x['nums']=sorted(T); print('fill',nm,'added',add,'total',len(T),x['nums'][-1])
# Darimi
H,order,P,m,d=pickle.load(open('darimi.pkl','rb')); num={k:P[v[0]]['num'] for k,v in m.items()}; used=set(num.values()); pn=mkpn(P,m); app=0;pl=0; T={}
for k in order:
    if k in num: T[num[k]]=H[k]; last=num[k]; continue
    first=norm(H[k]).split()[:1]
    if first and first[0] in('حدثنا','اخبرنا','حدثني','اخبرني') and last+1 in pn and last+1 not in used: last+=1; T[last]=H[k]; used.add(last); pl+=1
    else: T[last]+='\n'+H[k]; app+=1
nums=sorted(T); X['darimi']=dict(nums=nums,T=T,kb={n:(KT(pn[n]['kit']) or 'المقدمة',KT(pn[n]['bab'])) for n in nums}); print('darimi',len(nums),'appended',app,'placed',pl); fill('darimi',X['darimi'],P); PRN['darimi']=P
def arrange(nm,pf,first):
    d=json.load(open(S+nm+'.json')); H={h['idInBook']:clean(h['arabic']) for h in d['hadiths'] if h['arabic'].strip()}; order=[k for k in H]
    P=prnt(pf,r'^(\d+) ?-'); PRN[nm]=P; m=match(H,P); num={k:P[v[0]]['num'] for k,v in m.items()}
    c=collections.Counter(num.values()); num={k:v for k,v in num.items() if c[v]==1}
    used=set(num.values()); pn=mkpn(P,m); T={}; app=pl=0; last=0; desc=sum(a>b for a,b in zip([num[k] for k in order if k in num],[num[k] for k in order if k in num][1:]))
    for i,k in enumerate(order):
        if k in num: last=num[k]; T[last]=H[k]; continue
        nx=next((num[q] for q in order[i+1:] if q in num),None)
        if last+1 in pn and last+1 not in used and (nx is None or nx>last+1): last+=1; T[last]=H[k]; used.add(last); pl+=1
        elif last: T[last]+='\n'+H[k]; app+=1
    nums=sorted(T); X[nm]=dict(nums=nums,T=T,kb={n:(KT(pn[n]['kit']) or first,KT(pn[n]['bab'])) for n in nums})
    print(nm,'src',len(H),'print',len(P),'matched',len(num),'placed',pl,'appended',app,'descents',desc,'numbers',len(nums),nums[0],nums[-1]); fill(nm,X[nm],P)
arrange('aladab_almufrad','adab_a','الأدب المفرد'); arrange('shamail_muhammadiyah','sham_a','الشمائل المحمدية'); arrange('mishkat_almasabih','mishk_a','كتاب الإيمان')
import chars
for x_ in X.values(): x_['T']={n_:chars.fix(t_) for n_,t_ in x_['T'].items()}
def complete():
    # hadiths of the print that our text holds nowhere are added, with marks moved over from the aligned copies
    import sys,os; cwd=os.getcwd(); ns={}
    exec(open('/home/claude/work/audit/final.py').read().split('if __name__')[0],ns); os.chdir(cwd)
    for nm,P in PRN.items():
        x=X[nm]; W=ns['W']; G=set(); RS=ns['refsrc'](nm); st=collections.Counter()
        for t in x['T'].values(): w=W(t); G|=set(zip(w,w[1:],w[2:]))
        for p in P:
            t=clean(re.sub(r'(?<=[ةىء])(?=رض[يى])',' ',re.split(r'_{4,}|\[قال الشيخ|\[تعليق',re.sub(r'\(¬?\d+\)|¬|\[ص: ?\d+\]','',p['t']))[0]))
            t=re.sub(r'^(?:\[\d+\]|\s|\((?:متفق عليه|صحيح|حسن|ضعيف|موضوع|لم ?تتم دراسته|إسناده|ضعيف جدا|منكر|لا أصل له|جيد|شاذ|باطل)[^()]{0,40}\))+','',t)
            w=W(t); g=list(zip(w,w[1:],w[2:]))
            if len(g)<5: st['short']+=1; continue
            c=sum(y in G for y in g)/len(g)
            if c>.55: st['have']+=1; continue
            v=re.sub(r' +([،.؛:])',r'\1',ns['transfer'](t,[],RS)[0]); n=p['num']; print('   ',nm,n,'new number' if n not in x['T'] else 'joined',round(c,2),t[:90].replace('\n','|'),'| at',x['T'].get(n,'-')[:50].replace('\n','|'))
            bag=set(w); own=set(W(x['T'].get(n,'')))
            if n in x['T'] and (nm.startswith('mishkat') or len(bag&own)/len(bag)>.45): st['variant']+=1; continue
            if n in x['T']: x['T'][n]+='\n'+v
            else: x['T'][n]=v; x['kb'][n]=(KT(p['kit']) or x['kb'][max([z for z in x['kb'] if z<n],default=min(x['kb']))][0],KT(p['bab']))
            st['added']+=1
        # a number whose text was left under the number before it gets its own place back
        PN={}
        for p in P: PN.setdefault(p['num'],p)
        for n in range(1,max(x['T'])+1):
            if n in x['T'] or n not in PN: continue
            t=clean(re.split(r'_{4,}|\[قال الشيخ|\[تعليق',re.sub(r'\(¬?\d+\)|¬|\[ص: ?\d+\]','',PN[n]['t']))[0]); t=re.sub(r'^(?:\[\d+\]|\s|\([^()]{2,40}\))+','',t)
            w=W(t); g=set(zip(w,w[1:]))
            if len(w)<3: st['gap-empty']+=1; continue
            pv=max([z for z in x['T'] if z<n],default=None); kb=(KT(PN[n]['kit']) or x['kb'][pv][0],KT(PN[n]['bab'])); done=False
            segs=x['T'][pv].split('\n') if pv else []
            best=(0,0)
            for i in range(1,len(segs)):
                q=W(segs[i]); h=set(zip(q,q[1:]))
                if h: best=max(best,(len(g&h)/min(len(g),len(h)),i))
            if best[0]>.5:
                i=best[1]; rest=segs[:i]; 
                x['T'][n]='\n'.join(segs[i:]); x['T'][pv]='\n'.join(rest); x['kb'][n]=kb; st['split']+=1; continue
            near=[z for z in x['T'] if abs(z-n)<4]; 
            if any(len(g&set(zip(W(x['T'][z]),W(x['T'][z])[1:])))/max(1,len(g))>.75 for z in near): st['in-neighbour']+=1; continue
            x['T'][n]=re.sub(r' +([،.؛:])',r'\1',ns['transfer'](t,[],RS)[0]); x['kb'][n]=kb; st['gap-filled']+=1
        x['T']={k:v.strip() for k,v in x['T'].items()}
        x['nums']=sorted(x['T']); print('complete',nm,dict(st),len(x['nums']),x['nums'][-1],'gaps',[i for i in range(1,x['nums'][-1]+1) if i not in x['T']][:40])
complete()
b=json.load(open('/home/claude/work/data2/books/bulugh_almaram.json')); ch={c['id']:clean(c['arabic']) for c in b['chapters']}
X['bulugh_almaram']=dict(nums=[h['idInBook'] for h in b['hadiths']],T={h['idInBook']:clean(h['arabic']) for h in b['hadiths']},kb={h['idInBook']:(ch.get(h['chapterId'],''),'') for h in b['hadiths']})
w=json.load(open(A+'book_nawawi40.json'))
X['nawawi40']=dict(nums=[h['idInBook'] for h in w['hadiths']],T={h['idInBook']:clean(h['arabic']) for h in w['hadiths']},kb={h['idInBook']:('الأربعون النووية','') for h in w['hadiths']})
s=V(); d_=s.d; res={}
DAR=[p['id'] for p in d_.P if p['id'] not in d_.dead and norm(p['name']).startswith('عبد الله بن عبد الرحمن بن الفضل')]; print('DAR',[(i,d_.P[i]['name'],len(s.T[i])) for i in DAR])
for a in s.T[DAR[0]]:
    v=s.auth.get(a) or set(); v=set(v)|{'darimi'}; s.auth[a]=v
FULL={'darimi','aladab_almufrad','shamail_muhammadiyah'}
for bk_,nm_ in(('aladab_almufrad','محمد بن اسماعيل بن ابراهيم بن المغيره'),('shamail_muhammadiyah','محمد بن عيسي بن سوره')):
    q_=[p['id'] for p in d_.P if p['id'] not in d_.dead and norm(p['name']).startswith(nm_)]; print(bk_,[(d_.P[i]['name'][:60],len(s.T[i])) for i in q_])
    for a in s.T[q_[0]]: s.auth[a]=set(s.auth.get(a) or ())|{bk_}
import edges as ED_; ED_.SB['aladab_almufrad']={'بخ','خ','ع','خت','عخ','م','4','د','ت','س','ق'}; ED_.SB['shamail_muhammadiyah']={'تم','ت','ع','4','خ','م','د','س','ق'}; ED_.SB['darimi']={'خ','م','ع','4','د','ت','س','ق'}
def comp(m,t,loose=False):
    # a Companion named in the heading of the hadith: accepted only when one Companion alone bears the full name given
    nm=re.sub(r'^(ابي|ابا) ','ابو ',' '.join(m['toks'])); es=elems(nm,True)
    if len(es)<2: return None
    after=norm(t[m['e']:m['e']+40])
    if not loose and not after.startswith('رضي'): return None
    c={i:v for i,v in d_.cands(nm).items() if i in R}
    if not c: return None
    t_=max(c.values()); top=[i for i,v in c.items() if v>=t_-1]
    sa=[i for i in top if R[i]['sahabi']]
    return sa[0] if len(sa)==1 and (len(top)==1 or c[sa[0]]==t_ and sum(c[i]==t_ for i in top)==1 or len(es)>=3) else None

def gate(m,sg,b):
    nm=' '.join(m['toks'])
    if max(m['lt'],m['rt'])>=3 or m.get('def'): return True
    es=elems(nm,True); q=d_.Q[m['id']]
    if nm in d_.alias and len(d_.alias[nm])==1 and m['id'] in d_.alias[nm]: return True
    c=d_.cands(nm); t=max(c.values()) if c else 0
    same=[i for i,v in c.items() if v>=t-1]
    if len(es)>=2 and es[0][0]=='I' and es[1][0]=='B' and q.ism==es[0][1] and q.fa and q.fa[0]==es[1][1]: return len(same)==1 or max(m['lt'],m['rt'])>=2
    return min(m['lt'],m['rt'])>=2
HD=re.compile(r'(?<![\u0621-\u064a])[وَ]*[عﻋ][\u064b-\u0652]*ن[\u064b-\u0652]*\s+')
KN={'ابو موسي الاشعري':'عبد الله بن قيس بن سليم','سهل بن سعد':'سهل بن سعد بن مالك','سهل بن سعد الساعدي':'سهل بن سعد بن مالك','ابو العباس سهل بن سعد الساعدي':'سهل بن سعد بن مالك','بريده':'بريده بن الحصيب','اسامه بن زيد':'اسامه بن زيد بن حارثه','ابو زيد اسامه بن زيد بن حارثه':'اسامه بن زيد بن حارثه','ثوبان':'ثوبان بن بجدد','معاويه':'معاويه بن ابي سفيان','معاويه بن ابي سفيان':'معاويه بن ابي سفيان','ابو سعيد سعد بن مالك بن سنان الخدري':'سعد بن مالك بن سنان','ابو هريره عبد الرحمن بن صخر':'ابو هريره الدوسي','ابو ذر جندب بن جناده':'ابو ذر الغفاري','ابو عبد الله جابر بن عبد الله الانصاري':'جابر بن عبد الله بن عمرو بن حرام','ابي بن كعب':'ابي بن كعب بن قيس','ابو المنذر ابي بن كعب':'ابي بن كعب بن قيس','سلمان':'سلمان الفارسي','سلمان الفارسي':'سلمان الفارسي','ابو يعلي شداد بن اوس':'شداد بن اوس','شداد بن اوس':'شداد بن اوس','طلحه بن عبيد الله':'طلحه بن عبيد الله بن عثمان','ام عطيه':'نسيبه','ابو ايوب الانصاري':'خالد بن زيد بن كليب','اسماء بنت ابي بكر':'اسماء بنت ابي بكر','اسماء بنت ابي بكر الصديق':'اسماء بنت ابي بكر','عمر بن ابي سلمه':'عمر بن ابي سلمه بن عبد الاسد','سعيد بن زيد':'سعيد بن زيد بن عمرو','ابو ثعلبه الخشني جرثوم بن ناشر':'ابو ثعلبه الخشني'}
KI={}
for k_,h_ in KN.items():
    z=[i for i in R if norm(R[i]['name']).startswith(h_) and R[i]['sahabi']]
    if len(z)==1: KI[k_]=z[0]
    else: print('KN?',k_,[(R[i]['name'][:50]) for i in z][:4])
EN=re.compile(r'[،,\s]*(?:ر[\u064b-\u0652]*ض[\u064b-\u0652]*[يى]|(?<=\s)ق[\u064b-\u0652]*ا[\u064b-\u0652]*ل|(?<=\s)أ[\u064b-\u0652]*ن|(?<=\s)ع[\u064b-\u0652]*ن[\u064b-\u0652]*\s|[:،])')
def heads(t,loose=False):
    # «وعن فلان رضي الله عنه»: the name between عن and رضي
    out=[]
    for h in HD.finditer(t):
        e=re.compile(r'[،,\s]*ر[\u064b-\u0652]*ض[\u064b-\u0652]*[يى]').search(t,h.end(),h.end()+110) if not loose else EN.search(t,h.end(),h.end()+110)
        if not e: continue
        nm=t[h.end():e.start()].rstrip(' ،,-–\n'); n=norm(nm)
        n=re.sub(r'^(امير المومنين|ام المومنين) ','',n); n=re.sub(r'^(ابي|ابا) ','ابو ',n); n=re.sub(r' (ايضا|ابي) $',' ',n)
        if not n or len(n.split())>11 or re.search(r'(^| )(عن|قال|ان|قالت|عنه|عنها|رسول|النبي|و.* بن .* و)( |$)',n): continue
        q=s.defid.get(n,KI.get(n))
        if q is None and n in d_.alias:
            z=[i for i in d_.alias[n] if i in R and R[i]['sahabi']]
            if len(z)==1 and len(d_.alias[n])==1: q=z[0]
        mm=dict(toks=n.split(),s=h.end()+len(nm)-len(nm.lstrip()),e=h.end()+len(nm),id=q)
        if q is None: mm['id']=comp(mm,t,loose)
        if mm['id'] is None: mm['mub']=1
        out.append([[mm]])
    return out
for bk,x in X.items():
    MU=collections.Counter(); cx_=[]; L=[]; c=collections.Counter(); ex=[]
    for n in x['nums']:
        t=x['T'][n]; segs=IS.parse(t)
        for sg in segs: s.run(sg,bk)
        if bk not in FULL: segs=heads(t,bk=='mishkat_almasabih')
        for sg in segs:
            for lv in sg:
                for m in lv:
                    if m.get('mub'): c['mub']+=1; MU[norm(t[m['s']:m['e']])]+=1; continue
                    if bk not in FULL: c['id']+=1; ex.append((n,t[m['s']:m['e']],R[m['id']]['name'][:60])); continue
                    if m['id'] is not None and not gate(m,sg,bk): m['id']=None; c['gate']+=1
                    if bk not in FULL and m['id'] is not None and not m.get('def') and len(' '.join(m['toks']).split())<2: m['id']=None
                    if bk not in FULL and m['id'] is None:
                        q_=comp(m,t)
                        if q_ is not None: m['id']=q_; c['comp']+=1; cx_.append((t[m['s']:m['e']],R[q_]['name'][:70]))
                        else: m['mub']=1
                    c['id' if m['id'] is not None else 'un']+=1; ex.append((n,t[m['s']:m['e']],R[m['id']]['name'][:60] if m['id'] in R else None))
        L.append((n,segs))
    res[bk]=L; print('MU',MU.most_common(60)); print(bk,len(x['nums']),dict(c)); random.seed(3)
    for z in random.sample(ex,16): print('    ',z)
    print('  UN',collections.Counter(DIA.sub('',z[1]) for z in ex if z[2] is None).most_common(25))
pickle.dump((X,res),open('xbooks.pkl','wb'))
