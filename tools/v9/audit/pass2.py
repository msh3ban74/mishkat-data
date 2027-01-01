exec(open('/home/claude/work/audit/apply.py').read().split("pickle.dump(B,")[0])
HW=re.compile(r'(?:^|\s)[وفبك]?[\u064b-\u0652]*ا[\u064b-\u0652]*ل[\u064b-\u0652]*\s*$')
OE=re.compile(r'(?:\s)(?:عن|من|على|إلى|و|في|بن|ابن|أبي|الذي|قال في)\s*$')
def body(s): return stripd(s)
import html
def CL(s): return re.sub(r'\s+([،.؛:])',r'\1',re.sub(r'\s+',' ',re.sub('[\u200b-\u200f\ufeff]','',s))).strip()
WRONG={'bukhari':{62,2019,2353,3323,3428,4006,4790,5173,5859,5911,6104,6678,7070,7129,7209,7338},'tirmidhi':{749,1397,1624,2349,2700,2729,3002},'nasai':{631,1162,1164,1750,2070,2651,3974,4930,5710}}
TARGET={}; by_pair=[]
for q in ['bukhari','abudawud','nasai','ibnmajah','malik']:
    for l in open(f'n_{q}'):
        m=re.match(r'^([\d.]+) (\d+) [\d.]+ ([OFA][\d.]+) \[(\d+)[^\]]*\] (.*)',l)
        if m and float(m[1])>.6 and not re.search('ابو عبد الله|قال ابو داود|ابو عبد الرحمن|كذا عند القاضي|قال ابن ماجه',m[5]): TARGET.setdefault(q,{}).setdefault(int(m[4]),[]).append(m[3])
LTT=re.compile(r'[\u0621-\u064a]')
NMM=str.maketrans('إأآٱىةؤئ','اااايهوي')
def lets(s):
    o=[];p=[]
    for m in LTT.finditer(s):
        if m[0] in 'ـء': continue
        o.append(m[0].translate(NMM)); p.append(m.start())
    return ''.join(o),p
def tailcont(t,src):
    return tailcont_(t,src,12) or next((z for k in (9,7) for z in [tailcont_(t,src,k)] if z and re.match('باب|كتاب|ابواب',z[0])),None)
def tailcont_(t,src,k):
    src=src.replace('صلى الله عليه وسلم','ﷺ')+' '*0 if len(t)<0 else src
    a,_=lets(t.replace('\ufdfa','صلى الله عليه وسلم')); c,p=lets(src)
    if len(a)<k+6: return None
    j=c.rfind(a[-k:])
    if j<0 or j+k>=len(c): return None
    j+=k; mid=p[j]-p[j-1]==1 or not re.search(r'[\s،.؛:»"\)\]-]',src[p[j-1]+1:p[j]])
    return c[j:],mid,p[j-1],p[j]
for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah','malik']:
    x=B[b]; new,why,TJ,log,by=pickle.load(open(f'fix_{b}.pkl','rb')); U=pickle.load(open(f'U_{b}.pkl','rb')); RS=refsrc(b); st=collections.Counter(); sh_=[]
    REFG=collections.defaultdict(set); R,_,_=RS; RW=[W(r[2]) for r in R]
    for r,w in zip(R,RW):
        for g in zip(w,w[1:],w[2:]): REFG[g].add(r[0])
    two=collections.defaultdict(set)
    for g,s in REFG.items():
        if len(s)>1: two[g]=s
    inv=collections.defaultdict(list)
    for i,w in enumerate(RW):
        for g in set(zip(w,w[1:],w[2:])): inv[g].append(i)
    TG=set()
    for bab,t in TJ.values():
        w=W(bab+' '+t); TG|=set(zip(w,w[1:],w[2:]))
    ns=x['nums']; tw={n:W(x['T'][n]) for n in ns}; OWN=set()
    for w in tw.values(): OWN|=set(zip(w,w[1:],w[2:]))
    for v in TJA[b].values(): w=W(v if isinstance(v,str) else ' '.join(v)); OWN|=set(zip(w,w[1:],w[2:]))
    for k,n in enumerate(ns):
        t=x['T'][n]; t0=t
        # web-page debris
        if re.search(r'&bull;|&copy;|&nbsp;|&lt;|https?://|www\.',t):
            L=[l for l in t.split('\n') if not re.search(r'&bull;|&copy;|https?://|www\.|الموقع القديم',l)]; t=html.unescape('\n'.join(L)).replace('\u00a0',' ').strip(); st['web']+=1; sh_.append(('web',n,t0[-160:],t[-60:]))
        # chapter words glued to the end without the word باب
        if b=='bukhari' and '\n' in t:
            cut=None; p=0
            for m in re.finditer('\n',t):
                w=W(t[m.end():]); g=list(zip(w,w[1:],w[2:])); l1=W(t[m.end():].split('\n')[0]); g1=list(zip(l1,l1[1:],l1[2:]))
                if not g1 or sum(y in REFG for y in g1)/len(g1)>.5: continue
                if len(g)>=4 and sum(y in TG for y in g)/len(g)>.6 and sum(y in REFG for y in g)/len(g)<.3: cut=m.start(); break
            if cut:
                c=t[cut:].strip(); t=t[:cut].rstrip(); st['tail-cut']+=1; sh_.append(('tail',n,c[:80],t[-50:])); q=ns[k+1] if k+1<len(ns) else None
                if q and q not in TJA[b]: TJA[b][q]=fin(c)
        pt=''
        if by.get(n): pt=cuth(re.sub(r'\n(?=[،.؛:»")])','','\n'.join(tidy(U[i]['t'],b) for i in by[n])))
        if n in WRONG.get(b,()):
            nt=hw_style(transfer(pt,[],RS)[0],b)
            if W(nt): sh_.append(('renum',n,t[:90],nt[:120])); t=nt; st['renumbered']+=1
        if (b,n) in {('tirmidhi',3604),('bukhari',5441)}:
            have=set(zip(tw[n],tw[n][1:]))
            for i in by[n] if n==3604 else by[5442]:
                u=tidy(U[i]['t'],b); w=W(u); g=list(zip(w,w[1:]))
                if len(g)>8 and sum(y in have for y in g)/len(g)<.86 and 'الأسودين' not in re.sub('[\u064b-\u0652]','',u):
                    t=t.rstrip()+'\n'+hw_style(transfer(cuth(u),[],RS)[0],b).strip(); st['route-added']+=1; sh_.append(('route',n,u[:140]))
            pt=''
        for q in (n-1,n-2):
            if not pt and b in('bukhari','nasai','abudawud','ibnmajah') and by.get(q) and n not in by:
                p_=cuth(re.sub(r'\n(?=[،.؛:»")])','','\n'.join(tidy(U[i]['t'],b) for i in by[q])))
                if W(p_) and (tailcont(t,p_) or (b,n)==('bukhari',6283)): pt=p_; by_pair.append((b,n,q))
        if (b,n)==('bukhari',4970): t=t[:t.index('تَقُولُ».')+len('تَقُولُ».')] if 'تَقُولُ».' in t else t
        if (b,n)==('bukhari',1853): t=t.replace('(خ)','ح')
        if (b,n)==('bukhari',5124): t=re.sub(r'\{الْ$','{الْكِتَابُ أَجَلَهُ} تَنْقَضِيَ الْعِدَّةُ.',t)
        if not W(t) and W(pt): t=hw_style(transfer(pt,[],RS)[0],b); st['empty-filled']+=1; sh_.append(('empty',n,t[:120],t[-60:]))
        z=tailcont(t,pt) if W(pt) else None
        
        good=z and re.match('باب|كتاب|ابواب',z[0]) and (z[1] or ('\n' not in pt[z[2]:z[3]] and not re.search(r'[.»"\]﴾}]\s*$',t)))
        if good and not z[1]:
            w9=W(pt[z[3]:])[:8]; g9=list(zip(w9,w9[1:],w9[2:])); good=bool(g9) and sum(y in REFG for y in g9)/len(g9)>.5
        z_=re.sub('^(صلي|عليه|رضي|رحم|عز|تعالي|سبحان|تبارك|والله(سبحانهوتعالي)?اعلم).*','',z[0]) if z else ''
        if (b,n) in {('ibnmajah',2746),('ibnmajah',3962)}: good=False
        if good:
            full=transfer(pt,[],RS)[0]; z2=tailcont(t,full)
            if z2:
                q0=z2[3]
                if z2[1]:
                    while q0>0 and not full[q0-1].isspace() and full[q0-1] not in '«("﴿{': q0-=1
                    t=re.sub(r'[^\s«("﴿{]+$','',t).rstrip(' ')
                    if not t.endswith(('«','(','"','﴿','{')): t+=' '
                else: t=t.rstrip()+' '
                t+=hw_style(re.sub(r'[“”"]','',full[q0:]),b).strip(); st['mid-cut']+=1; sh_.append(('mid',n,t0[-50:],t[-len(full[q0:])-30:][:200]))
        elif z and len(z_)>=8:
            rem=pt[z[3]:]; w9=W(rem); g9=list(zip(w9,w9[1:],w9[2:]))
            if len(g9)>=2 and not re.match('باب|كتاب|ابواب|سوره',z[0]):
                o9=sum(y in OWN for y in g9)/len(g9); r9=sum(y in REFG for y in g9)/len(g9)
                if o9<.5:
                    if not z[1] and (b,n)!=('muslim',7) and (r9>=.6 or b=='malik' or (b,n) in {('bukhari',2224),('bukhari',4744),('tirmidhi',1021)}):
                        full=transfer(pt,[],RS)[0]; z2=tailcont(t,full)
                        if z2: t=t.rstrip()+('\n' if '\n' in full[z2[2]:z2[3]] else ' ')+hw_style(re.sub(r'[“”"]','',full[z2[3]:]),b).strip(); st['tail-added']+=1; sh_.append(('added',n,t0[-40:],t[-min(220,len(full)-z2[3]+20):]))
                    else: st['print-only']+=1; sh_.append(('ponly',n,round(o9,1),round(r9,1),t[-40:],rem[:200]))
        if W(pt):
            pg=set(zip(W(pt),W(pt)[1:],W(pt)[2:])); nx=set()
            for q in (n+1,n+2,n+3):
                if by.get(q):
                    w=W('\n'.join(tidy(U[i]['t'],b) for i in by[q])); nx|=set(zip(w,w[1:],w[2:]))
            tk=ctok(t); K=[k2 for _,_,k2 in tk]; l=max((j+3 for j in range(len(K)-2) if (K[j],K[j+1],K[j+2]) in pg),default=0)
            r=K[l:]; g=list(zip(r,r[1:],r[2:]))
            if l and len(g)>=3:
                f=sum(y in nx for y in g)/len(g); o=sum(y in REFG for y in g)/len(g)
                 
                m=re.match(r'(?:و?حدثن[اي]|أخبرن[اي])\s',stripd(t[tk[l][0]:])[:14]); h0=t[:tk[l][0]]
                if f>=.8 and len(r)>=8 and m and not re.search(r'[٠-٩]+\s*-\s*$',h0):
                    c=re.sub(r'[\s•\-٠-٩]+$','',h0); sh_.append(('unglue',n,c[-60:],t[tk[l][0]:][:110])); t=c; st['unglued']+=1
        if '•' in t:
            i0=t.index('•'); w=W(t[i0:]); g=list(zip(w,w[1:],w[2:])); nx=set()
            for q in range(n+1,n+6):
                v=tw.get(q,[]); nx|=set(zip(v,v[1:],v[2:]))
            f=sum(y in nx for y in g)/max(1,len(g)); sh_.append(('bullet',n,round(f,2),t[i0:i0+70]))
            t=t[:i0].rstrip() if f>.7 else t.replace('•','').replace('  ',' ')
            st['bullet']+=1
        if re.search(r'\.{8,}',t): t=re.sub(r'\s*\.{8,}\s*','\n',t).strip(); st['dots']+=1; sh_.append(('dots',n,t[-90:]))
        end=bool(HW.search(t) or OE.search(body(t)))
        pw=None
        if end and by.get(n):
            pt=cuth(re.sub(r'\n(?=[،.؛:»")])','','\n'.join(tidy(U[i]['t'],b) for i in by[n]))); pw=W(pt)
            tt=tw[n]; q=len(set(zip(tt,tt[1:]))&set(zip(pw,pw[1:])))/max(1,len(tt)-1)
            if len(pw)>=len(tt)-1 and q>.6 and not OE.search(pt) and not HW.search(pt):
                # finish the sentence with the print's own ending
                B_=ctok(pt); A_=[k2 for _,_,k2 in ctok(HW.sub('',t))]; best=None
                for j in range(len(B_),2,-1):
                    if [z for _,_,z in B_[j-3:j]]==A_[-3:]: best=j; break
                if best and best<len(B_):
                    full,_=transfer(pt,[],RS); tk=ctok(full); piece=full[tk[best][0]:] if len(tk)==len(B_) else None
                    if piece: 
                        h=HW.search(t); t=(t[:h.start()] if h else t).rstrip()+' '+re.sub(r'[“”"]','',hw_style(piece,b)).strip(); st['finished']+=1; end=False; sh_.append(('fin',n,t0[-40:],t[-90:]))
            if end and len(pw)>len(tt): t=hw_style(transfer(pt,[],RS)[0],b); st['rebuilt']+=1; end=False; sh_.append(('reb',n,t0[-40:],t[-90:]))
        # an ending that only the other copies still have
        w=W(HW.sub('',t)); c=collections.Counter()
        if end or n in TARGET.get(b,{}):
            for g in set(zip(w,w[1:],w[2:])):
                l=inv.get(g,())
                if len(l)<200:
                    for i in l: c[i]+=1/len(l)
        if end and b=='bukhari' and '\n' in t and re.match(r'^\s*[﴿{(]',t[t.rindex('\n'):]): t=t[:t.rindex('\n')].rstrip(); st['verse-heading']+=1; end=False
        if end:
            A_=[k2 for _,_,k2 in ctok(HW.sub('',t))]
            for i,_ in sorted(c.most_common(8),key=lambda z:'AOF'.find(R[z[0]][0])):
                rt=CL(R[i][2]); rb=ctok(rt); kk=[z for _,_,z in rb]; j=next((j for j in range(len(kk),4,-1) if kk[j-5:j]==A_[-5:]),None) if len(A_)>11 else None
                if j and j<len(kk) and len(kk)-j<90 and len(set(zip(w,w[1:]))&set(zip(kk,kk[1:])))/max(1,len(w)-1)>.6:
                    h=HW.search(t); piece=re.sub(r'[“”"]','',rt[rb[j][0]:]); t=(t[:h.start()] if h else t).rstrip()+' '+hw_style(piece,b).strip(); st['finished-ref']+=1; end=False; sh_.append(('finR',n,t0[-40:],t[-100:])); break
        for rid in TARGET.get(b,{}).get(n,[]):
            i=next(i for i in range(len(R)) if R[i][0]+R[i][1]==rid)
            t2,info=edit(t,CL(R[i][2]),b,RS,set(),set(),two)
            ins=[y for y in info['ins'] if len(W(y))>=4]
            if ins and not info['cut'] and len(ins)==1 and n!=5613: t=hw_style(t2,b); st['two-source']+=1; sh_.append(('two',n,ins[0][:260],'')); break
        if end and HW.search(t) and b=='tirmidhi': t=re.sub(r'\n[^\n]{0,24}$','',t); st['dangling-dropped']+=1
        if HW.search(t) or OE.search(body(t)): st['still-open']+=1; sh_.append(('OPEN',n,t[-80:],''))
        t=re.sub(r'\s*(\n(\[[٠-٩]+ - ومن سورة [^\]\n]*\]|[٠-٩]+ ?/? ?م|ت|تم|\(ص\))|\[الحديث [٠-٩]+ - أطرافه? في:[^\n]*|(?<=[.»"]) ?\(ح\)| \[)\s*$','',t)
        t=re.sub(r'(?<=[^\d\s])\d$','',t) if b=='nasai' else re.sub(r'(?<=[»"])\d$','',t)
        if t!=t0: x['T'][n]=fin(t)
    print('==',b,dict(st))
    for z in sh_: print('  ',*[str(q).replace('\n','|') for q in z])

r757=next(r[2] for r in refsrc('bukhari')[0] if r[0]=='A' and r[1]=='757')
TJA['bukhari'][775]=(TJA['bukhari'].get(775,'')+'\n'+fin(hw_style(CL(r757),'bukhari'))).strip(); 
X=TJA['bukhari']; X[1]='وَقَوْلُ اللَّهِ جَلَّ ذِكْرُهُ: {إِنَّا أَوْحَيْنَا إِلَيْكَ كَمَا أَوْحَيْنَا إِلَى نُوحٍ وَالنَّبِيِّينَ مِنْ بَعْدِهِ}'
OWNB=set()
for t_ in B['bukhari']['T'].values():
    w=W(t_); OWNB|=set(zip(w,w[1:],w[2:]))
for k_ in list(X):
    v=re.sub(r'^[٠-٩]+ - ','',X[k_].split('•')[0]).strip(); w=W(v); g=list(zip(w,w[1:],w[2:])); nb=set()
    for q_ in range(k_-3,k_+2):
        w_=W(B['bukhari']['T'].get(q_,'')); nb|=set(zip(w_,w_[1:],w_[2:]))
    if not w or (len(g)>=6 and sum(y in nb for y in g)/len(g)>.75 and not re.match(r'[و]?(قول|قال|قوله|يذكر)',re.sub('[\u064b-\u0652]','',v))): print('PDROP',k_,v[:160].replace('\n','|')); del X[k_]
    else: X[k_]=v
print('P775',TJA['bukhari'][775][:900])
import sys; sys.path.insert(0,'/home/claude/work/py'); import chars
for x_ in B.values(): x_['T']={n_:chars.fix(t_) for n_,t_ in x_['T'].items()}
X=TJA['bukhari']
for k_ in X: X[k_]=chars.fix(X[k_])
pickle.dump(B,open('/home/claude/work/py/books.pkl','wb')); pickle.dump(TJA,open('tj.pkl','wb'))

print(by_pair)
