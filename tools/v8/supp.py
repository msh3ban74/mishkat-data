# supplement persons lacking in the TK digital text from Tahdhib al-Tahdhib (Ibn Hajar)
import re,pickle,collections
from graph import *; import isnad as IS; from build import desig; import taq
def ttentries():
    t=open('/home/claude/work/src/tt.txt',encoding='utf8').read().split('#META#Header#End#',1)[1]
    t=re.sub(r'\bms\d+\b','',t); t=re.sub(r'\s*PageV\d+P\d+\s*\n# ?',' ',t); t=re.sub(r'\n# PageV\d+P\d+[^\n]*\n# ?',' ',t); t=re.sub(r'PageV\d+P\d+','',t)
    t=t.replace('\n~~',' ')
    out=[];cur=None
    for ln in t.split('\n'):
        if ln.startswith('###'): cur=None; continue
        if not ln.startswith('# '): continue
        b=ln[2:].strip()
        m=re.match(r'^(?:\d+\s*[_\-–]?\s*)?"?\s*((?:[\u0621-\u064a4]{1,5}\s+|تمييز\s*){1,10})[-–_]\s*([^"]{2,40})"\s*\d*\s*(.*)$',b)
        if m:
            sg=[];ok=True
            for w in m.group(1).split():
                if w=='تمييز': sg.append(w); continue
                if w=='الستة': sg.append('ع'); continue
                r=desig(w)
                if r is None: ok=False; break
                sg+=r
            if ok:
                cur=dict(sig=sg,txt=m.group(2).strip()+' '+m.group(3)); out.append(cur); continue
        if cur is not None: cur['txt']+='\n'+b
    return out
def namelist(txt):
    ws=IS.words(txt); i=0; out=[]
    while i<len(ws):
        w=ws[i][0]
        r=IS.name_at(ws,i,txt,allow_w=(w.startswith('و') and len(w)>2 and (w not in IS.NAMEHEAD)))
        if r and (r['toks'] or r['rel']): out.append((txt[r['s']:r['e']],None,'')); i=max(r['nx'],i+1)
        else: i+=1
    return out
if __name__=='__main__':
    d=DB(); IS.setvocab(d)
    TT=ttentries(); print('tt',len(TT))
    E,res=pickle.load(open('taq.pkl','rb'))
    Q=[mkperson(dict(id=k,head=re.split(r'روى|رأى| وعنه|, ',e['txt'])[0][:160],sig=e['sig'])) for k,e in enumerate(TT)]
    ix=collections.defaultdict(list)
    for q in Q: ix[q.ism].append(q)
    P=d.P; add=0; un=[e for e in E if e['no'] not in res and ('تمييز' not in e['sig'] or 'يحيى ابن يحيى ابن كثير' in e['t'])]
    for e in un:
        q=taq.mk(e['txt'],0); c=[]
        for b in ix.get(q.ism,[]):
            n=0
            for x,y in zip(q.fa,b.fa):
                if x==y: n+=1
                else: break
            if n<min(len(q.fa),len(b.fa)): continue
            s=2*n+ (2 if set(e['sig'])==set(b.sig) else 1 if set(e['sig'])&b.sig else -2)+len(q.laq&(b.laq|b.oth))+(2 if q.kun&b.kun else 0)
            c.append((s,b.id))
        c.sort(reverse=True)
        T=S=[];tail='';hd=e['txt']; src='taqrib'
        if c and c[0][0]>=4 and (len(c)<2 or c[0][0]>c[1][0]):
            t=TT[c[0][1]]['txt']; src='tt'
            m=re.search(r'(?:روى|وروى|رأى[^.]{0,40}وروى)?\s*عن\s',t); m2=re.search(r'\s(?:و|روى )عنه\s',t)
            if m and m2 and m.start()<m2.start():
                hd=t[:m.start()]; T=namelist(t[m.end():m2.start()])
                endm=re.search(r'وغيرهم|وآخرون|وجماعة|\.|\sقال\s|\sذكره\s|\sوقال\s|\sقلت',t[m2.end():]); en=m2.end()+(endm.start() if endm else 300)
                S=namelist(t[m2.end():en]); tail=t[en:]
            else: hd=t[:120]; tail=t
        # persons from taqrib: name = taqrib name phrase
        nm=taq.nameof(e['txt'])
        hh=re.sub(r'\s(?=(?:أبو|أبا)\s)','، ',(hd if src=='tt' else nm))
        hh=re.sub(r'(ابن|بن)، أب[ويا]',lambda m:m.group(1)+' أبي',hh)
        if norm(nm) in('','بن') or re.search(r'(^|\s)عن\s',nm) or 8484<=e['no']<=8525 or e['no']>=8790: continue
        p=dict(id=len(P),num=None,sig=[x for x in e['sig']],name=nm,head=hh[:220],T=[(a,None,'') for a,_,_ in T],S=[(a,None,'') for a,_,_ in S],tail=tail,pos=2e6+add,ed=src,taq=e['no'])
        P.append(p); res[e['no']]=(p['id'],99); add+=1
    print('added',add,collections.Counter(p.get('ed') for p in P))
    pickle.dump((P,[dict(raw=x['raw']) for x in d.X]),open('tk2.pkl','wb')); pickle.dump((E,res),open('taq2.pkl','wb'))
    for p in P[-add::25]: print(p['name'][:50],p['sig'],[a for a,_,_ in p['T']][:5],[a for a,_,_ in p['S']][:5])
