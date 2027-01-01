exec(open('/home/claude/work/audit/reb.py').read())
def hw_style(t,b):
    V='[\u064b-\u0652]'
    t=re.sub(r'(?<![\u0621-\u0652])عَنْ (?=ا[\u0621-\u064a]%s?[\u0621-\u064a])'%V,'عَنِ ',t); t=re.sub(r'(?<![\u0621-\u0652])مِنْ (?=ال)','مِنَ ',t); t=re.sub(r'(?<![\u0621-\u0652])مِنْ (?=ا[بسمن]%s?[\u0621-\u064a])'%V,'مِنِ ',t)
    if b in('bukhari','nasai','tirmidhi'):
        D='[\u064b-\u0652\u0670]*'; sp=r'\s+'
        pat=sp.join(D.join(w)+D for w in ['صلى','الله','عليه','وسلم']); t=re.sub(pat,'ﷺ',t)
    if b=='bukhari':
        D='[\u064b-\u0652\u0670]*'
        for w,s in (('عنهما','﵄'),('عنها','﵂'),('عنهم','﵃'),('عنه','﵁')):
            t=re.sub(r'\s+'.join(D.join(x)+D for x in ['رضي','الله',w])+r'(?![\u0621-\u064a])',s,t)
    return t
def runs(m):
    r=[];s=None
    for i,x in enumerate(list(m)+[True]):
        if not x and s is None: s=i
        if x and s is not None: r.append((s,i)); s=None
    return r
def compare(tw,pw):
    """(words of print missing in ours, words of ours not in print), as runs"""
    hp=[False]*len(pw); ht=[False]*len(tw)
    for o in Indel.opcodes(tw,pw):
        if o.tag=='equal':
            for x in range(o.src_start,o.src_end): ht[x]=True
            for x in range(o.dest_start,o.dest_end): hp[x]=True
    return runs(hp),runs(ht)
HEAD=re.compile(r'(?:^|\n)[\s\d\[\](){}٠-٩.–\-﷽*]*(?:باب|كتاب|أبواب|تفريع|آخر |يليه|ويليه|سورة|بسم الله|ذكر )')
def stripd(s): return re.sub('[\u064b-\u065f\u0670]','',s)
def ctok(t):
    """canonical words with their character ranges in t"""
    o=[]; 
    hon=[(m.start(),m.end()) for m in HN.finditer(t)]
    for a,z,k in toks(t):
        if any(x<=a<y for x,y in hon): continue
        k=C.SHORT.get(k,k)
        if k: o.append((a,z,k))
    return o
_D='[\u064b-\u065f\u0670]*'
def _p(x): return r'\s+'.join(_D.join(re.escape(c) for c in w)+_D for w in x.split())
HN=re.compile('|'.join(_p(x) for x in ['صلى الله عليه وآله وسلم','صلى الله عليه وسلم','صلى الله عليه و سلم','رضي الله تعالى عنه','رضي الله عنهما','رضي الله عنهم','رضي الله عنها','رضي الله عنه','عليه السلام','عز وجل','تعالى']))
def edit(t,pt,b,RS,nb,pnb,REFG):
    info=dict(ins=[],cut=[])
    pts='\n'.join(x for x in pt.split('\n'))
    # 1. a heading of the next chapter glued to the end
    pg=set(); w=[k for _,_,k in ctok(pts)]; pg=set(zip(w,w[1:],w[2:]))
    sd=t
    for m in HEAD.finditer(stripd(t)):
        # position in the vocalised text
        c=0;pos=0
        for pos,ch in enumerate(t):
            if c==m.start(): break
            if not('\u064b'<=ch<='\u065f' or ch=='\u0670'): c+=1
        tail=t[pos:]; w=[k for _,_,k in ctok(tail)]; g=list(zip(w,w[1:],w[2:]))
        if pos<15 : continue
        if (g and sum(x in pg for x in g)/len(g)<.35) or (not g and not ''.join(w) in ''.join(pg and [k for _,_,k in ctok(pts)][-6:])):
            if b!='bukhari' and len(w)>25 and not (b=='tirmidhi' or 'الخطيب' in stripd(tail)): break
            info['cut'].append(tail.strip()); t=t[:pos].rstrip(); break
    # 2. words of the print that two copies confirm and ours lacks
    A=ctok(t); B=ctok(pts); aw=[k for _,_,k in A]; bw=[k for _,_,k in B]; ed=[]
    ops=Indel.opcodes(aw,bw); 
    # merge neighbouring non-equal ops separated by <2 equal words
    seg=[];cur=None
    for o in ops:
        if o.tag=='equal' and (o.src_end-o.src_start>=2 or cur is None):
            if cur: seg.append(cur); cur=None
            continue
        if cur is None: cur=[o.src_start,o.src_end,o.dest_start,o.dest_end]
        else: cur[1]=o.src_end; cur[3]=o.dest_end
    if cur: seg.append(cur)
    for a0,a1,b0,b1 in seg:
        ins=b1-b0; rem=a1-a0
        if ins-rem<3 and not(a1==len(aw) and rem==0 and ins>=2): continue
        run=bw[max(0,b0-2):b1+2]; g=list(zip(run,run[1:],run[2:]))
        if not g: continue
        conf=sum(bool(REFG.get(x)) for x in g)/len(g)
        if conf<.7: continue
        if sum(x in nb for x in g)/len(g)>.55: continue
        txt=pts[B[b0][0]:B[b1-1][1]]
        if re.match(r'\W*(باب|كتاب|أبواب|سورة)\b',txt) and b0>0 and '\n' in pts[B[b0-1][1]:B[b0][0]] and a0==len(aw): continue   # the print's own glued heading
        if rem>0:
            # replace only when our words there are a fragment of the print's
            r=aw[a0:a1]; 
            if sum(x in bw[b0:b1] for x in r)/rem<.6: continue
        ed.append((a0,a1,b0,b1))
    for a0,a1,b0,b1 in reversed(ed):
        s0=B[b0][0]; s1=B[b1][0] if b1<len(B) else len(pts)
        piece,_=transfer(pts,[t],RS) if False else (None,None)
        ctx0=B[max(0,b0-4)][0]; full,_=transfer(pts[ctx0:s1],[],RS)
        # cut the context words off again
        lead=len(toks(pts[ctx0:s0])); tk=toks(full); piece=full[tk[lead][0]:] if lead<len(tk) else ''
        piece=re.sub(r'["“”0-9]|\[[^\]]*$','',piece)
        if piece.count('«')!=piece.count('»') and (t.count('«')+piece.count('«'))!=(t.count('»')+piece.count('»')): piece=re.sub('[«»]','',piece)
        piece=piece.strip()
        if not piece: continue
        st_=A[a0][0] if a0<len(A) else len(t); en=A[a1][0] if a1<len(A) else (len(t) if a1>a0 or a0==len(A) else st_)
        before=t[:st_] if a0<len(A) else t; after=t[en:] if a0<len(A) else ''
        if a0==len(A): 
            # a word cut in half at the very end («أَهْلَ الْ»)
            before=re.sub(r'(\s)ا[\u064b-\u0652]*ل[\u064b-\u0652]*$',r'\1',before)
            before=before.rstrip(); 
            if before and before[-1] in '.»"' and not piece[0] in '،.': before+='\n' if before[-1]=='.' else ' '
            else: before+=' '
        t=before+piece+('' if not after or piece[-1:].isspace() else ' ')+after
        info['ins'].append(re.sub(r'\s+',' ',piece))
    t=re.sub(r'[ \t]+',' ',t); t=re.sub(r' +([،.؛:])',r'\1',t).strip()
    return t,info
def cuth(pt):
    L=pt.split('\n')
    while len(L)>1 and re.match(r'^\W*(باب|كتاب|أبواب|سورة)(?![\u0621-\u064a])',L[-1]) and re.search(r'[.»"”﴾}\]]\s*$|وسلم\W*$|ﷺ\W*$',L[-2]): L.pop()
    return '\n'.join(L)
def build(b):
    U=pickle.load(open(f'U_{b}.pkl','rb')); T={h['idInBook']:h['arabic'] for h in C.mine(b)}; RS=refsrc(b); REFG=collections.defaultdict(set)
    for (r,_,x),w in zip(RS[0],(W(x[2]) for x in RS[0])):
        for g in zip(w,w[1:],w[2:]): REFG[g].add(r)
    by=collections.defaultdict(list); log=[]
    if b=='muslim':
        mnum(U); R,src,_,tw=assign(b,[dict(u,num=None) for u in U],T,[u['num'] for u in U]); cur=0; N=[]
        for i,u in enumerate(U):
            n=u['num']
            if n is None or i<190: n=R[i] or cur
            if n<cur or n>cur+60 or (n>cur+1 and R[i]!=n and any(R[j]==cur+1 for j in range(i,min(len(U),i+40)))): n=cur
            if n>cur: cur=n
            N.append(cur)
        # numbers the print spells differently: found through our own text
        have=sorted(set(N)); import bisect
        for r in [x for x in range(1,3034) if x not in set(N)]:
            lo=have[bisect.bisect(have,r)-1]; 
            for i in [i for i in range(len(U)) if R[i]==r and N[i]==lo]: N[i]=r
        for i in range(1,len(N)):
            if N[i]<N[i-1]: N[i]=N[i-1]
        for i,n in enumerate(N): by[n].append(i)
    else:
        if b=='malik':
            for u in U: u['num']=None
        R,src,_,tw=assign(b,U,T); pv=0
        for i,u in enumerate(U):
            n=R[i]
            if b=='malik' and src[i]=='own': n=None
            if n is None: 
                log.append(('orphan',i,pv,u['t'][:80])); n=pv
            by[n].append(i); pv=n
    tw={n:W(t) for n,t in T.items()}; new={}; st=collections.Counter(); ns=sorted(set(T)|set(by)); why={}
    TJ={}
    for k,n in enumerate(ns):
        us=by.get(n,[])
        tj='\n'.join(U[i]['tj'] for i in us if U[i]['tj'])
        if tj: TJ[n]=(U[us[0]]['bab'],tj)
        if not us: st['no-unit']+=1; continue
        pt='\n'.join((f"({U[i]['num']}) " if b=='muslim' and U[i]['num'] and U[i]['num']!=n and i>=190 and re.match(r'[\s(]*\(\d',U[i]['t']) else '')+tidy(U[i]['t'],b) for i in us if len(tidy(U[i]['t'],b))>8)
        pt=re.sub(r'\n(?=[،.؛:»")])','',pt); pt=cuth(pt)
        if n in T and b!='muslim':
            pw=W(pt); ms,ex=compare(tw[n],pw)
            # text our edition keeps under a neighbouring number is not missing
            nb=set()
            for q in ns[max(0,k-2):k+3]:
                if q!=n and q in tw: nb|=set(zip(tw[q],tw[q][1:],tw[q][2:]))
            pnb=set()
            for q in ns[max(0,k-2):k+3]:
                if q!=n:
                    for i in by.get(q,[]): w=W(U[i]['t'].replace('§',' ')); pnb|=set(zip(w,w[1:],w[2:]))
            own=set(tw[n])
            def real(w,z,s): 
                g=list(zip(w,w[1:],w[2:])); return not g or sum(x in z for x in g)/len(g)<.6
            t2,info=edit(T[n],pt,b,RS,nb,pnb,REFG)
            if not info['ins'] and not info['cut']: st['same']+=1; continue
            new[n]=hw_style(t2,b); why[n]=info; st['edited']+=1; st['ins']+=bool(info['ins']); st['cut']+=bool(info['cut'])
            continue
        t,q=transfer(pt,[T[n]] if n in T else [],RS); new[n]=hw_style(t,b); st['new' if n not in T else 'rebuilt']+=1; st['tk<95']+=q<.95
    pickle.dump((new,why,TJ,log,dict(by)),open(f'fix_{b}.pkl','wb'))
    print(b,dict(st),'orphans',len(log),'tarjama',len(TJ),flush=True); return new,why
if __name__=='__main__':
    for b in sys.argv[1:]: build(b)
