import re,json,collections,pickle,difflib
from tkparse import norm,DIA
S='/home/claude/work/src/'; A='/home/claude/work/orig/'
def clean(t):
    t=re.sub(r' ?\bL\d{2,5}\b','',t)
    t=re.sub('[\u200c\u200b\u200d\u200e\u200f\ufeff]','',t); t=re.sub(r'[ \u00a0]{2,}',' ',t); t=re.sub(r'\s+([،.:؛])',r'\1',t); t=re.sub(r'\n\s*\n+','\n',t); return t.strip()
def prnt(f,numre):
    t=open(S+f,encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b ?','',t); t=re.sub(r'\n?(?:# )?PageV\d+P\d+','',t); t=t.replace('\n~~',' ')
    P=[];kit=bab='';cur=None
    for l in t.split('\n'):
        if l.startswith('### '):
            h=re.sub(r'^### [|$]+ ?','',l).strip(); m=re.match(numre,h)
            if m: cur=dict(num=int(m.group(1)),t='',kit=kit,bab=bab); P.append(cur); continue
            if re.match(r'^\[(ص|تعليق|قال الشيخ)',h): 
                if 'تعليق' in h or 'قال الشيخ' in h: cur=None
                continue
            h2=re.sub(r'^\[?\s*\d+\s*-\s*','',h).strip(' []:')
            if not h2: continue
            n=norm(h2)
            if re.match(r'^(و?من )?(كتاب|كتب) ',n): kit=h2; bab=''
            elif re.match(r'^الفصل ',h2): bab=(bab.split(' — الفصل')[0]+' — '+h2) if bab and not bab.startswith('الفصل') else h2
            else: bab=h2
            cur=None
        elif cur is not None: cur['t']+=' '+l.lstrip('# ')
    return P
def sh(t):
    w=[x for x in norm(t).split()]; return {' '.join(w[i:i+3]) for i in range(len(w)-2)}
def match(H,P,strip=0):
    ix=collections.defaultdict(list); SP=[]
    for i,p in enumerate(P):
        s=sh(p['t']); SP.append(s)
        for x in s: ix[x].append(i)
    N=len(P); out={}
    import math
    cand=[]
    for k,t in H.items():
        s=sh(t); c=collections.Counter()
        for x in s:
            if x in ix and len(ix[x])<80:
                for i in ix[x]: c[i]+=math.log(N/len(ix[x]))
        for i,_ in c.most_common(6):
            j=len(s&SP[i])/max(1,min(len(s),len(SP[i]))); j2=len(s&SP[i])/max(1,len(s|SP[i])); cand.append((j*.4+j2,k,i))
    cand.sort(reverse=True); uk=set();ui=set()
    for v,k,i in cand:
        if v<.55 or k in uk or i in ui: continue
        out[k]=(i,v); uk.add(k); ui.add(i)
    return out
