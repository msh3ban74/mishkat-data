# -*- coding: utf-8 -*-
import re,json,pickle,collections
from tkparse import *
from names import *
def strip_marks(s):
    s=re.sub(r'\s*PageV\d+P\d+\s*\n?(?:# |~~)?',' ',s)
    s=re.sub(r'</?span[^>]*>','',s)
    s=s.replace('\n~~',' ')
    return s
FN=re.compile(r'\(\s*\d+\s*\)')
def sect(raw,keys_start,keys_end):
    pass
def parse_list(txt):
    """split a teacher/student list into (name,sigs|None)"""
    out=[]
    # protect (sig) ; remove footnote numbers except a lone (4) after name end
    txt=re.sub(r'\(\s*(?:[1-35-9]|\d\d+)\s*\)','',txt)
    txt=re.sub(r'\(\s*4\s*\)(?=\s*(?:بن|ابن|أبي|أبو|عبد|\())','',txt)
    txt=re.sub(r'\s+',' ',txt)
    items=re.split(r'\s*[،,؛]\s*(?=و|ثم)|(?<=\))\s*\.?\s*(?=و[^\s])|\.\s+(?=و)',txt)
    for it in items:
        it=it.strip(' .،')
        if not it: continue
        sig=None; wk=False
        for m in re.finditer(r'\(([^()]*)\)',it):
            p=parse_sig(re.sub(r'[^\u0621-\u064a4 ]',' ',m.group(1)))
            if p: 
                sig=(sig or [])+p
        name=re.split(r'\(|\s-\s|\s–\s|،|:| يقال| ويقال| ولم | وقيل | مرسل| إن كان| وهو ',it)[0].strip()
        name=re.sub(r'^و(?=\S)','',name)
        out.append((name,sig,it))
    return out
RO=re.compile(r'(?:^|\n|# |\. )\s*(?:و)?(?:روى|يروي|حدث|سمع)?\s*(?:عن|روى عن)\s*:')
def split_entry(raw):
    txt=strip_marks(raw)
    m1=re.search(r'(?:روى|وروى|يروي|رووا) عن\s*:|\n#? ?عن\s*:|سمع من\s*:',txt)
    m2=re.search(r'(?:روى|وروى|يروي|رووا|روت)\s*عنه[اـم]?\s*(?:\(\s*\d+\s*\))?\s*:|\n#? ?وعنه\s*:|روى عنه ',txt)
    if not m1: m1=re.search(r'روت عن\s*:|روى عن ',txt)
    T=S='';tail=''
    head=txt[:min([m.start() for m in(m1,m2) if m] or [len(txt)])]
    def para(st):
        # list runs to paragraph end, but paragraph may be broken by page (already glued); continue if next paragraph starts w/ 'و' + has sigs or prior doesn't end with '.'
        e=txt.find('\n#',st)
        while e!=-1:
            seg=txt[st:e].rstrip()
            nxt=txt[e+2:e+60].strip()
            if not re.search(r'[.]\s*(\(\s*\d+\s*\))?\s*$',seg) and not re.match(r'(روى|وروى|قال|وقال|ذكره)',nxt): e=txt.find('\n#',e+2)
            else: break
        return txt[st:] if e==-1 else txt[st:e], (len(txt) if e==-1 else e)
    end=0
    if m1:
        seg,e=para(m1.end()); 
        if m2 and m2.start()>m1.start() and m2.start()<e: seg=txt[m1.end():m2.start()]; e=m2.start()
        T=seg; end=max(end,e)
    if m2:
        seg,e=para(m2.end()); S=seg; end=max(end,e)
    tail=txt[end:] if end else ''
    return head,T,S,tail
def desig(tok):
    """decompose glued sigla token"""
    if tok in SIG: return [tok]
    def rec(x):
        if not x: return []
        for L in (2,1):
            if x[:L] in SIG and len(x)>=L:
                r=rec(x[L:])
                if r is not None: return [x[:L]]+r
        return None
    return rec(tok) if len(tok)<=7 else None
def head_info(head):
    h=head.replace('\n#',' ').replace('\n',' ')
    h=FN.sub('',h); h=re.sub(r'\s+',' ',h).strip(' -–—)(].')
    h=re.sub(r'^(?:\(?مكرر\)?|من)\s*[-–—]?\s*','',h)
    m=re.match(r'^([^:]{1,60}):\s*(.*)$',h)
    if m:
        toks=re.sub(r'[^\u0621-\u064a4 ]',' ',m.group(1)).split(); sig=[]
        for t in toks:
            r=desig(t)
            if r is None: sig=None; break
            sig+=r
        if sig: return sig,m.group(2).strip(' -–—')
    # no colon: leading single sigla
    toks=h.split(' '); sig=[]; i=0
    while i<len(toks) and toks[i].strip('،.-–') in SIG and not(toks[i]=='ابن'): sig.append(toks[i].strip('،.-–')); i+=1
    if sig and i<len(toks):
        rest=' '.join(toks[i:])
        g=re.match(r'^(ق|س|ت|د|ع|م|4|خ)\s?(?=(محمد|عبد|أبو|أحمد|الحسن|الحسين|علي|عمر|يحيى|إبراهيم|سعيد|يزيد))',rest)
        if g: sig.append(g.group(1)); rest=rest[g.end():]
        return sig,rest.strip(' -–—:')
    return [],h
import collections
if __name__=='__main__':
    o,x=parse_tk()
    P=[];seen={}
    for e in o:
        head,T,S,tail=split_entry(e['raw'])
        sig,name=head_info(head)
        name=name.replace('عبيد الله سعيد بن يحيى','عبيد الله بن سعيد بن يحيى').replace('عقبة بن ثعلبة بن عمرو أسيرة','عقبة بن عمرو بن ثعلبة بن أسيرة').replace('حماد بن بن سلمة','حماد بن سلمة').replace('عبيد الله بن عتبة بن مسعود الباهلي','عبيد الله بن عبد الله بن عتبة بن مسعود الهذلي')
        first=re.split(r'(?<=[^\d])\.\s|\n',name)[0]
        key=(e['num'],norm(first)[:25])
        tl,sl=parse_list(T),parse_list(S)
        if key in seen:
            p=seen[key]
            if len(tl)+len(sl)>len(p['T'])+len(p['S']): p.update(T=tl,S=sl,tail=tail,sig=sig or p['sig'],name=first,head=name)
            continue
        p=dict(id=len(P),num=e['num'],sig=sig,name=first,head=name,T=tl,S=sl,tail=tail,pos=e['i'],pg=(re.search(r'PageV(\d+)P(\d+)',e['raw']) or [None,None,None])[0]); P.append(p); seen[key]=p
    X=[]
    nx=0
    for e in x:
        head,T,S,tail=split_entry(e['raw'])
        tl,sl=parse_list(T),parse_list(S)
        sig,name=head_info(head)
        nh=norm(head[:600])
        full = (len(tl)+len(sl)>=5 or (len(tl)+len(sl)>=2 and len(tail)>60)) and not re.search(r'(^|\s)(وهم|الاوهام)',nh[:40]) and not re.search(r'اسمه\s*:|وغير(ه|ها|هم|واحد)\s*\.?$',head[:300]+(T.strip()[-12:] if len(tl)<3 else '')) and not re.search(r'هكذا|(ياتي|تقدم) في',norm(e['raw'][:900]) if len(tl)+len(sl)<5 else '')
        if re.search(r'\((?:[خمدتسق4ع]|\s)+\)\s*[،,]',e['raw'][:60]):   # a split continuation of the previous narrator's list
            pv=o[e['after']-1]; 
            for p in P:
                if p['pos']==pv['i']:
                    hdl=parse_list(strip_marks(e['raw']).split('\n# روى عنه')[0]); p['T']+=hdl; p['S']+=sl; p['tail']=p['tail'] or tail; print('cont->',p['name'][:40],len(hdl),len(sl)); break
            continue
        if full:
            first=re.split(r'(?<=[^\d])\.\s|\n',name)[0]; nx+=1
            P.append(dict(id=len(P),num=e['num'],sig=sig,name=first,head=name,T=tl,S=sl,tail=tail,pos=e['after']-0.5+nx*1e-5,pg=(re.search(r'PageV(\d+)P(\d+)',e['raw']) or [None])[0])); continue
        X.append(dict(raw=strip_marks(e['raw']),T=parse_list(T),S=parse_list(S)))
    import jk
    def k5(n): return ' '.join(norm(re.sub(r'^.*شيخ آخر يقال له|تمييز','',n)).split()[:7])
    have={}
    for p in P: have.setdefault(' '.join(norm(re.sub(r'تمييز','',p['name'])).split()[:6]),[]).append(p)
    nums=collections.defaultdict(list)
    for p in P: nums[p['num']].append(p)
    add=0; ADD=[]
    for e in jk.load():
        head,T,S,tail=split_entry(e['raw']); sig,name=head_info(head)
        tl,sl=parse_list(T),parse_list(S)
        if len(tl)+len(sl)<1: continue
        first=re.split(r'(?<=[^\d])\.\s|\n',name)[0]
        nk=' '.join(norm(re.sub(r'تمييز','',first)).split()[:6])
        if nk in have or not nk: continue
        # fuzzy: same number & near-same name
        import difflib
        nn=norm(first)[:40]
        if any(difflib.SequenceMatcher(None,nn,norm(p['name'])[:40]).ratio()>.6 for p in nums[e['num']]+nums[e['num']-1]+nums[e['num']+1]): continue
        if max([difflib.SequenceMatcher(None,nn,norm(p['name'])[:40]).ratio() for p in P if norm(p['name'])[:4]==nn[:4]] or [0])>.86: continue
        add+=1; p=dict(id=len(P),num=e['num'],sig=sig,name=first,head=name,T=tl,S=sl,tail=tail,pos=1e6+add,ed='JK'); ADD.append(p); P.append(p)
    print('added from JK',add); 
    for p in ADD: print('  JK',p['num'],p['sig'],p['name'][:80],len(p['T']),len(p['S']))
    print('promoted',nx); pickle.dump((P,X),open('tk.pkl','wb'))
    print(len(P),len(X),'nosig',sum(not p['sig'] for p in P),'noT',sum(not p['T'] for p in P),'noS',sum(not p['S'] for p in P))
    print('edges',sum(len(p['T'])+len(p['S']) for p in P),'withsig',sum(1 for p in P for z in p['T']+p['S'] if z[1]))
