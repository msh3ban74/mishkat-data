# final linking on the cleaned texts + Mizzi (Tuhfa) evidence
import pickle,json,collections,re,sys
from vit import *
books=pickle.load(open('books.pkl','rb'))
s=V(); tot=collections.Counter(); res={}
for b in books:
    res[b]=[]
    for n in books[b]['nums']:
        segs=IS.parse(books[b]['T'][n])
        for sg in segs: s.run(sg,b)
        res[b].append((n,segs))
pickle.dump(res,open('res.pkl','wb'))
import subprocess; subprocess.run(['python3','tver.py'],stdout=subprocess.DEVNULL)
ent=pickle.load(open('tuhfa.pkl','rb')); tl=pickle.load(open('tlink.pkl','rb')); d=s.d
src=open('tver2.py',encoding='utf8').read(); exec(src[src.index('def rn('):src.index('ok=dif=0')])
Rm={(b,n):sg for b,L in res.items() for n,sg in L}; st=collections.Counter(); confl=[]
SG={'bukhari':'خ','muslim':'م','abudawud':'د','tirmidhi':'ت','nasai':'س','ibnmajah':'ق'}
def near(X,m):
    c=d.cands(' '.join(m['toks'])) if m['toks'] else {}
    return X in c and c[X]>=max(c.values())-1
for (b,n),(i,si) in tl.items():
    e=ent[i]; segs=[x for x in Rm[(b,n)] if len(x)>=3]
    if si>=len(segs): continue
    C=rn(e['comp']); T=rn(e['tab'])
    body=re.split(r'(?<![\u0621-\u064a])(?=(?:%s) (?:في|فيه|عن|\())'%SG[b],e['t'])
    names=[]
    for bd in body[1:]:
        nm=[re.split(r'[،,؛.]|\sبه\b|\sو(?=عن)|\(| - ',x)[0].strip() for x in re.split(r'(?<![\u0621-\u064a])(?:عن|حدثنا|حدثني|سمع|سمعت) ',bd)][1:]
        names.append([x for x in nm if 2<len(x)<70])
    for sg in segs:
        for k,lv in enumerate(sg):
            for m in lv:
                if m.get('mub'): continue
                if k==len(sg)-1 and C is not None and near(C,m):
                    if m['id'] is None and m['dom']: m['id']=C; m['tuh']=1; st['comp+']+=1
                    elif m['id'] is not None and m['id']!=C: confl.append((b,n,' '.join(m['toks']),d.P[m['id']]['name'][:40],d.P[C]['name'][:40],e['comp'][:60])); m['cf']=1
                    elif m['id']==C: m['tuh']=1; st['comp=']+=1
                elif k>=len(sg)-3 and T is not None and near(T,m) and not any(mm['id']==T for l2 in sg for mm in l2):
                    if m['id'] is None and m['dom']: m['id']=T; m['tuh']=1; st['tab+']+=1
                    elif m['id'] is not None and m['id']!=T and k==len(sg)-2: confl.append((b,n,' '.join(m['toks']),d.P[m['id']]['name'][:40],d.P[T]['name'][:40],e['tab'][:60])); m['cf']=1
                elif m['id'] is not None and m['id'] in(T,C): m['tuh']=1
                if m['id'] is None and m['dom'] and names:
                    # the same spot of the chain as spelled out by al-Mizzi
                    prev=sg[k-1] if k else []
                    got=set()
                    for nm in names:
                        for q,x in enumerate(nm):
                            if k==0: 
                                if q>1: break
                                cc=d.cands(x); h={i for i in m['dom'] if i in cc and cc[i]>=max(cc.values())-1}
                                if len(elems(x))>len(elems(' '.join(m['toks']),True)) and len(h)==1: got|=h
                            elif q+1<len(nm) and any(p['id'] is not None and p['id'] in d.cands(x) for p in prev):
                                cc=d.cands(nm[q+1]); h={i for i in m['dom'] if i in cc and cc[i]>=max(cc.values())-1}
                                if len(h)==1 and norm(nm[q+1])!=' '.join(m['toks']): got|=h
                    if len(got)==1: m['id']=next(iter(got)); m['tuh']=1; st['mid+']+=1
print(st,'conflicts',len(confl))
for c in confl[:200:4]: print('  ',c)
# ---- final gate: nothing is shown on a guess ----
KEEPCF={'بن عمر','حيوه','محمد بن كعب','صهيب'}
gate=collections.Counter()
for b,L in res.items():
    for n,sgs in L:
        for sg in sgs:
            for k,lv in enumerate(sg):
                for m in lv:
                    if m['id'] is None: continue
                    nm=' '.join(m['toks'])
                    if m.get('cf') and nm not in KEEPCF: m['id']=None; gate['conflict']+=1; continue
                    strong=max(m['lt'],m['rt'])>=3
                    if strong or m.get('tuh') or m.get('def'): continue
                    es=elems(nm,True); q=d.Q[m['id']]; okn=False
                    if len(es)>=2 and es[0][0]=='I' and es[1][0]=='B' and q.ism==es[0][1] and q.fa and q.fa[0]==es[1][1]:
                        c=d.cands(nm); t=max(c.values()); same=[i for i,v2 in c.items() if v2>=t-1]
                        okn = len(same)==1 or (m['lt']>=2 or m['rt']>=2)
                    elif nm in d.alias and len(d.alias[nm])==1 and m['id'] in d.alias[nm]: okn=True
                    elif min(m['lt'],m['rt'])>=2: okn=True
                    elif len(es)==1 and es[0][0] in('I','L') and len(d.cands(nm))==1: okn=True
                    if not okn: m['id']=None; gate['weak']+=1
print('gate',gate)
pickle.dump((res,confl),open('res2.pkl','wb'))
t=collections.Counter()
for b,L in res.items():
    for n,sgs in L:
        for sg in sgs:
            for lv in sg:
                for m in lv: t[b,'id' if m['id'] is not None else 'mub' if m.get('mub') else 'un']+=1
print(t)
