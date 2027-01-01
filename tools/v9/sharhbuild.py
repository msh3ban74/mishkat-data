# -*- coding: utf-8 -*-
"""Rebuild every commentary package from the printed hadith numbers inside the commentary itself."""
import re,json,gzip,collections,sys,math
from tkparse import norm,DIA
SRC='/home/claude/work/src/'; D='/home/claude/work/data2/'
META={'bukhari':('fath.txt','فتح الباري شرح صحيح البخاري — الحافظ ابن حجر العسقلاني'),'muslim':('s_muslim.txt','المنهاج شرح صحيح مسلم — الإمام يحيى بن شرف النووي'),'abudawud':('s_abudawud.txt','عون المعبود شرح سنن أبي داود — شمس الحق العظيم آبادي'),'tirmidhi':('s_tirmidhi.txt','تحفة الأحوذي شرح جامع الترمذي — محمد عبد الرحمن المباركفوري'),'nasai':('s_nasai.txt','حاشية السندي على سنن النسائي — نور الدين الحسيني السندي'),'ibnmajah':('s_ibnmajah.txt','حاشية السندي على سنن ابن ماجه — نور الدين الحسيني السندي'),'malik':('s_malik.txt','شرح الزرقاني على الموطأ — محمد بن عبد الباقي الزرقاني'),'bulugh_almaram':('s_bulugh.txt','سبل السلام شرح بلوغ المرام — محمد بن إسماعيل الصنعاني')}
def raw(f):
    t=open(SRC+f,encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b ?','',t)
    t=re.sub(r'<span class="matn-hr">[\s~]*</span>\s*Q.*?(?=\n# PageV)','',t,flags=re.S)   # حاشية مستقلة أسفل الصفحة
    return t
def clean(s):
    s=re.sub(r'</?span[^>]*>','',s)
    s=re.sub(r'\s*\n?#? ?PageV\d+P\d+\s*(?:\n# |\n~~)?','\x01',s)
    s=s.replace('\xa0',' ')
    s=re.sub(r'#{3} ?[|$]*[^\n]*','\n',s)
    s=s.replace('\n~~',' ').replace('\n# ','\n').replace('\n#','\n')
    s=re.sub(r'([^.؟!:\n])\s*\x01+\s*',r'\1 ',s); s=s.replace('\x01','\n')
    s=re.sub(r'\s*#\s*(?=[\[(]?[\d٠-٩]{1,4}[\])]? ?- )','\n',s); s=re.sub(r'(?<=\S) ?# ?(?=\S)',' ',s)
    s=re.sub(r'[ \t]+',' ',s); s=re.sub(r' *\n[ \n]*','\n',s).strip(' \n-')
    s=re.sub(r'(?<=\s)Q\s*',' ',s); s=re.sub(r'(^|\n)[#~ ]+',r'\1',s); s=re.sub(r'(قوله|قولها)\s*\n\s*',r'\1 ',s); s=re.sub(r'^[)\s.،-]+(?=\S)','',s); s=re.sub(r'\n+\d{1,4} ?-? ?$','',s).strip()
    s=re.sub(r'[ \t]*#[ \t]*(?=\n|$)','',s).strip()
    return s
def num_brackets(t,lo,hi,H):
    """segments by [N] with monotone validation"""
    ms=[(int(m.group(1)),m.start(),m.end()) for m in re.finditer(r'\[ ?(\d{1,4}) ?\]',t)]
    ms=[x for x in ms if lo<=x[0]<=hi]
    # longest chain with slack: keep markers that are consistent with neighbours
    keep=[]
    n=len(ms)
    for i,(k,s,e) in enumerate(ms):
        w=[ms[j][0] for j in range(max(0,i-6),min(n,i+7)) if j!=i]; w.sort()
        med=w[len(w)//2] if w else k
        if abs(k-med)<=45: keep.append((k,s,e))
    # LIS (non-decreasing)
    import bisect
    tails=[];idx=[];prev=[-1]*len(keep)
    for i,(k,_,_) in enumerate(keep):
        p=bisect.bisect_right(tails,k)
        if p==len(tails): tails.append(k); idx.append(i)
        else: tails[p]=k; idx[p]=i
        prev[i]=idx[p-1] if p else -1
    ch=[];i=idx[-1]
    while i!=-1: ch.append(keep[i]); i=prev[i]
    return ch[::-1],len(ms)
def hw(s): return [w for w in norm(s).split() if w not in ('عن','قال','الله','رسول','النبي','صلي','عليه','وسلم','بن','ابو','ابي','ان','في','من','علي','ما','لا','و','او','رضي','عنه','حدثنا','اخبرنا','ثم','الي','هو','كان','قوله','اي','هذا','له','به')]
class Voc:
    """restores tashkeel from the previously shipped (same print) vocalised text"""
    def __init__(s,b):
        E=json.load(gzip.open(D+f'sharh_{b}.json.gz'))['entries']
        s.v=[];
        for e in E: s.v+=[m.group() for m in re.finditer(r'[\u0621-\u065f\u0670\u0671]+',e['sharh'])]
        s.k=[DIA.sub('',w) for w in s.v]; s.ix={}
        for i in range(len(s.k)-3): s.ix.setdefault(tuple(s.k[i:i+4]),i)
    def apply(s,t):
        T=list(re.finditer(r'[\u0621-\u065f\u0670\u0671]+',t)); K=[DIA.sub('',m.group()) for m in T]; out=[];last=0;p=-1;hit=0
        for i,m in enumerate(T):
            w=m.group()
            if not(0<=p<len(s.k) and s.k[p]==K[i]):
                p=s.ix.get(tuple(K[i:i+4]),-1)
            if p>=0: w=s.v[p]; p+=1; hit+=1
            out.append(t[last:m.start()]); out.append(w); last=m.end()
        out.append(t[last:]); return ''.join(out),hit,len(T)
def align(units,H,order):
    """monotone DP of units (text) to hadith indexes by matn overlap"""
    import numpy as np
    df=collections.Counter(w for n in order for w in set(hw(H[n]))); N=len(order)
    inv=collections.defaultdict(list)
    for j,n in enumerate(order):
        h=hw(H[n]); 
        for g in set(zip(h,h[1:])): inv[g].append(j)
    best=np.zeros(N); back=[]
    for u in units:
        w=hw(u)[:60]; s=np.zeros(N)
        for g in set(zip(w,w[1:])):
            L=inv.get(g)
            if L: 
                v=math.log(N/len(L)+1)
                for j in L: s[j]+=v
        cm=np.maximum.accumulate(best); arg=np.zeros(N,int); m=-1;b=-1e9
        a=0
        for j in range(N):
            if best[j]>b: b=best[j]; a=j
            arg[j]=a
        pv=np.concatenate([[0],cm[:-1]]); pa=np.concatenate([[-1],arg[:-1]])
        # strictly next hadith, or skip this unit (no match)
        new=pv+np.where(s>0,s,-1)
        stay=best-0.01
        back.append((new>=stay,pa.copy(),s)); best=np.maximum(new,stay)
    j=int(best.argmax()); res=[None]*len(units)
    for i in range(len(units)-1,-1,-1):
        tk,pa,s=back[i]
        if tk[j]:
            res[i]=(j,float(s[j])) if s[j]>0 else None
            j=int(pa[j]); 
            if j<0: break
    return res
INTRO=[]
def build(b):
    f,title=META[b]; t=raw(f); H={h['idInBook']:h['arabic'] for h in json.load(open(D+f'books/{b}.json'))['hadiths']}
    hi=max(H); ent=collections.OrderedDict(); info={}
    if b in('bukhari','muslim','abudawud','tirmidhi','nasai'):
        ch,tot=num_brackets(t,1,hi,H)
        # cut point: back to the start of 'قوله' / chapter heading / paragraph
        cuts=[]
        for k,s,e in ch:
            c=s; pre=t[max(0,s-90):s]
            m=re.search(r'(قوله|قولها|وقوله)\W*$',pre)
            if m: c=s-len(pre)+m.start()
            # headings immediately above belong to this hadith
            ls=t.rfind('\n',0,c)
            head=t[ls+1:c]
            if re.match(r'^(# |~~|### [|$ ]*)?[^\n]{0,4}$',head) or head.startswith('###'):
                while True:
                    c=ls if ls>0 else c
                    ps=t.rfind('\n',0,ls)
                    line=t[ps+1:ls]
                    if re.match(r'^(### |# PageV|# </?span)',line) : ls=ps; continue
                    break
            cuts.append((k,c))
        for i,(k,c) in enumerate(cuts):
            e=cuts[i+1][1] if i+1<len(cuts) else len(t)
            x=re.sub(r'\[ ?%d ?\] ?'%k,'',t[c:e])
            # a heading «باب …» after text of k opens the next chapter: what follows it is not about k
            segs=re.split(r'(?=\n### [|$ ]*[^\n]*(?:باب|كتاب)[ :])',x)
            first=segs[0]; rest=segs[1:]
            if len(norm(first))<8 and rest: first+=rest.pop(0)
            while rest and len(clean(first))<12: first+=rest.pop(0)
            ent[k]=ent.get(k,'')+('\n' if k in ent else '')+clean(first)
            for q in rest:
                h=re.match(r'\n### [|$ ]*([^\n]*)',q).group(1); body=clean(q)
                if len(body)>=25: INTRO.append((b,k,h,body))
        info=dict(markers=tot,used=len(ch))
    elif b=='ibnmajah':
        from gate import Gate
        G=Gate(H); ms=list(re.finditer(r'\n### \| (\d{1,4}) - *',t)); U=[]
        for a,z in zip(ms,ms[1:]+[None]):
            x=t[a.end():z.start() if z else len(t)]; p=x.split('matn-hr',1)
            if len(p)<2: continue
            c=re.sub(r'^\s*</span>','',clean('>'.join(p[1].split('>')[1:]))); m=clean(p[0])
            for q in re.split(r'\n(?=[\d٠-٩]{1,4} - )',c):
                i=re.match(r'^[\d٠-٩]{1,4} - ',q)
                if i: m,_,q=q[i.end():].partition('\n')
                q=re.split(r'\n\[?باب ',q)[0].strip()
                if len(q)>=12: U.append((m,q))
        last=0; no=0
        for m,q in U:
            o,bs,w=G.score(m,-1); 
            if w is None or bs<.5: no+=1; continue
            ent[w]=ent.get(w,'')+('\n' if w in ent else '')+q
        info=dict(units=len(U),unmatched=no)
    else:
        if b=='malik':
            body=re.sub(r'<span class="matn">.*?</span>(?=<span class="matn-hr">)','',t,flags=re.S)
            # a unit opens where the commentary quotes the opening of the next report
            parts=re.split(r'(?=\n### \| \d+ - \d+)|(?=\n# \(?(?:و?حدثني\s|مالك عن|مالك أنه|مالك أن|و?قال يحيى))',body)
        else:
            parts=re.split(r'(?=\n#? ?\([\d٠-٩]{1,4}\) ?-)|(?=\n#? ?\(?و?عنه?ا? )|(?=\n# \(?(?:وعن|عن|وله|ولهما|ولمسلم|ولأحمد|وفي رواية|ولأبي) )',t)
        order=sorted(H); units=[clean(p) for p in parts]; r=align(units,H,order); cur=None
        for u,x in zip(units,r):
            if x and x[1]>=14: cur=order[x[0]]; ent[cur]=u
            elif cur is not None: ent[cur]+='\n'+u
        info=dict(units=len(units))
    if b in('bukhari','muslim','abudawud','tirmidhi','nasai'):
        ent,mv,weak=remap(ent,H); info.update(moved=mv,dropped=len(weak)); info['_w']=weak
    return title,H,finish(b,H,ent,info),info
KB={}
def finish(b,H,ent,info):
    from gate import Gate,grams
    import pickle
    if not KB: KB.update(pickle.load(open('books.pkl','rb')))
    G=Gate(H); nums=sorted(H); pos={n:i for i,n in enumerate(nums)}; put=collections.Counter()
    R=lambda a,c: __import__('difflib').SequenceMatcher(None,a,c).ratio()
    # chapter introductions
    if b in KB:
        kb=KB[b]['kb']
        for bb,k,h,body in INTRO:
            if bb!=b or k not in pos: continue
            hn=norm(re.sub(r'قوله|[()\d\-]','',h)); tgt=None
            bestr=.8
            for n in nums[max(0,pos[k]-3):pos[k]+30]:
                z=norm(re.sub(r'[\d\[\]()-]','',kb[n][1])) if n in kb else ''
                if not z: continue
                r_=1.0 if len(hn)>18 and len(z)>18 and (z.startswith(hn[:60]) or hn.startswith(z[:60])) else R(hn[:90],z[:90])
                if r_>bestr+.001: tgt,bestr=n,r_
            if tgt is None: put['intro-lost']+=1; continue
            o_,bs_,_=G.score(body,tgt)
            if bs_>=.45 and o_<.5*bs_: put['intro-other']+=1; continue
            t='«'+clean(h).strip(' ()')+'»\n'+body if clean(h) else body
            ent[tgt]=t+('\n'+ent[tgt] if ent.get(tgt) else ''); put['intro']+=1
    # a paragraph that opens with the opening of ANOTHER nearby hadith begins that hadith's commentary
    OP={n:[w for w in re.sub(r'^و','',norm(H[n])).split()][:14] for n in nums}
    def opening(p):
        p=re.sub(r'^[\[(]?\s*[\d٠-٩]{1,4}\s*[\])]?\s*-?\s*','',p); return re.sub(r'^و','',norm(p[:260])).split()[:14]
    def same(a,c): 
        m=min(len(a),len(c)); return m>=8 and sum(x==y for x,y in zip(a,c))/m>.6 or (m>=8 and R(' '.join(a[:m]),' '.join(c[:m]))>.82)
    mv=[]
    for k in list(ent):
        if k not in pos: continue
        ps=ent[k].split('\n'); out=[];cur=k;acc={}
        for i,p in enumerate(ps):
            if i and len(p)>50:
                o=opening(p); 
                if not same(o,OP[k]):
                    for n in nums[max(0,pos[k]-4):pos[k]+16]:
                        if n!=k and same(o,OP[n]) and G.score(p,n)[0]>.3: cur=n; break
            acc.setdefault(cur,[]).append(p)
        if len(acc)>1:
            ent[k]='\n'.join(acc.pop(k)); mv+=[(n,'\n'.join(z)) for n,z in acc.items()]
    for n,x in mv:
        if len(x)<60: continue
        if not ent.get(n): ent[n]=x; put['spill-moved']+=1
        else:
            a=grams(x); c=grams(ent[n])
            if len(a&c)/max(1,len(a))<.5: ent[n]=x+'\n'+ent[n]; put['spill-joined']+=1
            else: put['spill-dup']+=1
    # commentaries that quote the whole matn: the matn decides whose text it is
    if b in('malik','bulugh_almaram'):
        for k in sorted(ent):
            ent[k]=re.sub(r'^\s*(?:[\[(]?[\d٠-٩]{1,4}[\])]?\s*-\s*)+','',ent[k])
            o,bs,w=G.score(ent[k],k,1500)
            if bs>=.5 and o<.5*bs:
                x=ent.pop(k)
                if w not in ent: ent[w]=x; put['rehomed']+=1
                else: put['rehome-dup']+=1
    # final gate: a text that quotes another hadith's matn in full at its head and not its own is not shown
    for k in list(ent):
        if k not in pos: del ent[k]; continue
        ent[k]=ent[k].strip()
        if len(ent[k])<25: del ent[k]; continue
        o,bs,w=G.score(ent[k],k,500)
        if bs>=.6 and o<.35*bs: put['gate-drop']+=1; del ent[k]
    info.update(put); return ent
def remap(ent,H,probe=None,R=14,pen=7.0):
    '''editions drift: piecewise-constant offset between the commentary's printed number and the app's number,
    decided only by the words the commentary quotes from the hadith'''
    nums=sorted(H); pos={n:i for i,n in enumerate(nums)}; bg={}
    df=collections.Counter(w for n in nums for w in set(hw(H[n])))
    idf=lambda w: math.log(len(nums)/(df.get(w,0)+1)+1)
    def G(n):
        if n not in bg: h=hw(H[n]); bg[n]=(set(zip(h,h[1:])),set(h))
        return bg[n]
    K=sorted(ent); off=list(range(-R,R+1)); import numpy as np
    S=np.zeros((len(K),len(off)))
    for i,k in enumerate(K):
        w=hw((probe or ent)[k])[:120]; g=set(zip(w,w[1:])); ws=set(w)
        for j,o in enumerate(off):
            if k+o in H:
                a,c=G(k+o); S[i,j]=min(2.0*sum(idf(x[0])*.5+idf(x[1])*.5 for x in g&a)/3+sum(idf(x) for x in ws&c)*.25,25)
            else: S[i,j]=-3
    b=S[0]-np.abs(np.array(off))*.6; bk=[]
    for i in range(1,len(K)):
        m=b.argmax(); sw=b[m]-pen; arg=np.where(b>=sw,np.arange(len(off)),m); b=np.maximum(b,sw)+S[i]; bk.append(arg)
    j=int(b.argmax()); path=[j]
    for a in bk[::-1]: j=int(a[j]); path.append(j)
    path=path[::-1]; new=collections.OrderedDict(); moved=0; weak=[]
    for i,(k,j) in enumerate(zip(K,path)):
        o=off[j]; t=k+o
        if t not in H: continue
        if o: moved+=1
        m=S[i].max()
        # a clear quotation of another neighbour and nothing of this one => not trusted
        if S[i,j]<3 and m>=14: weak.append((k,t,round(S[i,j],1),round(m,1),k+off[int(S[i].argmax())])); continue
        new[t]=(new[t]+'\n'+ent[k]) if t in new else ent[k]
    return new,moved,weak
def verify(b,H,ent):
    """share of each entry's opening lemma bigrams that occur in its own matn vs the neighbours"""
    nums=sorted(H); pos={n:i for i,n in enumerate(nums)}; bg={}
    def G(n):
        if n not in bg: h=hw(H[n]); bg[n]=(set(zip(h,h[1:])),set(h))
        return bg[n]
    st=collections.Counter(); bad=[]
    for k,x in ent.items():
        if k not in pos: st['orphan']+=1; continue
        w=hw(x)[:160]; g=set(zip(w,w[1:])); ws=set(w)
        def sc(n): a,c=G(n); return 3*len(g&a)+len(ws&c)*.5
        own=sc(k); i=pos[k]; nb=[(sc(nums[j]),nums[j]) for j in range(max(0,i-4),min(len(nums),i+5)) if j!=i]
        m=max(nb)
        if own>=m[0]: st['own-best']+=1
        elif own>=.6*m[0] or own>=12: st['near']+=1
        else: st['bad']+=1; bad.append((k,round(own,1),m,x[:110].replace('\n',' / '),DIA.sub('',H[k])[:110].replace('\n',' ')))
    return st,bad
if __name__=='__main__':
    for b in (sys.argv[1:] or META):
        t,H,ent,info=build(b); wk=info.pop('_w',[])[:5]
        st,bad=verify(b,H,ent)
        old={e['num']:e['sharh'] for e in json.load(gzip.open(D+f'sharh_{b}.json.gz'))['entries']}; so,bo=verify(b,H,old)
        print('==',b,'hadith',len(H),'NEW',len(ent),info,dict(st),'| OLD',len(old),dict(so))
        print('   weak',wk)
        for z in sorted(bad,key=lambda z:z[1]-z[2][0])[:7]: print('    ',z)
