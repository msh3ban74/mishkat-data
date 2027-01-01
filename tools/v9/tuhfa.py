import re,pickle,json,collections,math
from graph import *; import isnad as IS
B={'خ':'bukhari','م':'muslim','د':'abudawud','ت':'tirmidhi','س':'nasai','ق':'ibnmajah'}
def load(d):
    t=open('/home/claude/work/src/tuhfa.txt',encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b','',t); t=re.sub(r'\n# PageV\d+P\d+','',t); t=t.replace('\n~~',' ').replace('PageV00P000','')
    L=t.split('\n'); comp=None; tab=None; ent=[]; cur=None
    for ln in L:
        m=re.match(r'^### [|$]+ ?(.*)$',ln)
        if m:
            h=m.group(1).strip()
            if re.match(r'^\[ص',h) or re.match(r'^\.{2,}$',h): continue
            mm=re.match(r'^\(?(\d{1,5})\)? ?-? ?(.*)$',h)
            if mm and (mm.group(2)=='' or mm.group(2).startswith(('حديث','[','('))): cur=dict(no=int(mm.group(1)),t=mm.group(2),comp=comp,tab=tab); ent.append(cur); continue
            if re.search(r'مسند\s',h) and ('عن النبي' in h or 'مسند' in h[:12]):
                x=re.sub(r'^.*?مسند\s+','',h); x=re.sub(r'\s*[،,]?\s*عن النبي.*$','',x); comp=x; tab=None; cur=None; continue
            if re.search(r'عن ',h): tab=re.split(r'[،,]?\s*-?\s*عن ',h)[0]; cur=None; continue
            if h.startswith('حديث') : 
                cur=dict(no=None,t=h,comp=comp,tab=tab); ent.append(cur); continue
            continue
        if cur is not None and ln.startswith('# '): cur['t']+=' '+ln[2:]
    return ent
def res_name(d,x):
    if not x: return None
    x=re.sub(r'-.*?-',' ',x); x=re.sub(r'\[.*?\]|\(.*?\)',' ',x); x=re.sub(r'ويقال[^،,]*','',x)
    c=d.cands(' '.join(norm(x).split()[:12]))
    if not c: c=d.cands(' '.join(norm(x).split()[:5]))
    if not c: return None
    t=max(c.values()); top=[i for i,v in c.items() if v>=t]
    return top if len(top)<=2 else None
if __name__=='__main__':
    d=DB(); IS.setvocab(d); ent=load(d); print('entries',len(ent))
    cc={}
    for e in ent:
        for k in('comp','tab'):
            if e[k] not in cc: cc[e[k]]=res_name(d,e[k])
            e[k+'id']=cc[e[k]]
    print('names',len(cc),'unres',sum(v is None for v in cc.values())); print([k for k,v in cc.items() if v is None][:30])
    for e in ent:
        m=re.match(r'^\s*(?:\[|\()?((?:[خمدتسق4ع]|خت|تم|سي|مد|بخ)(?:\s+(?:[خمدتسق4ع]|خت|تم|سي|مد))*)(?:\]|\))',e['t'].strip())
        n=norm(e['t']); e['n']=n.split()
        sg=set(re.findall(r'(?<![\u0621-\u064a])([خمدتسق])(?= (?:في|فيه|عن|\())',e['t'])); 
        if m: sg|=set(m.group(1).split())
        if '4' in sg: sg|={'د','ت','س','ق'}
        if 'ع' in sg: sg|=set(B)
        e['b']={B[x] for x in sg if x in B}
    pickle.dump(ent,open('tuhfa.pkl','wb'))
    print(collections.Counter(len(e['b']) for e in ent)); 
    for e in ent[2000:2003]: print(e['comp'],e['compid'],e['tab'],e['tabid'],e['b'],e['t'][:400])
