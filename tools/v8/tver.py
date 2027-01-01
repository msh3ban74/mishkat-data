import pickle,json,collections,math,sys,re
from graph import *
d=DB(); ent=pickle.load(open('tuhfa.pkl','rb')); res=pickle.load(open('res.pkl','rb'))
def k(x): return re.sub(r'(?<!\S)(ابي|ابا)(?= )','ابو',x)
STOP=set('حديث الحديث ان عن في من النبي صلي الله عليه وسلم قال رسول كان و لا ما علي الي به عنه فيه ابو ابي بن عبد يا هذا هو له لي ثم اذا او قصه وفيه وفي'.split())
terf=[]
for e in ent:
    t=re.sub(r'^\s*[\[(][^\])]{1,30}[\])]','',e['t'])
    t=re.split(r'(?<![\u0621-\u064a])(?:[خمدتسق]|خت|سي|تم)\s+(?:في|فيه|عن|\()|الحديث\s*[.]',t)[0]
    terf.append([w for w in norm(t).split() if w not in STOP and len(w)>2][:25])
df=collections.Counter(w for t in terf for w in set(t))
inv=collections.defaultdict(lambda:collections.defaultdict(list))
for i,(e,t) in enumerate(zip(ent,terf)):
    for b in e['b']:
        for w in set(t): inv[b][w].append(i)
for e in ent: e['s']=' '+k(' '.join(e['n']))+' '
link={}
stat=collections.Counter(); bad=[]
for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah']:
    H={h['idInBook']:h['arabic'] for h in json.load(open(f'/home/claude/work/data/mishkat-data/books/{b}.json'))['hadiths']}
    for num,segs in res[b]:
        segs=[s for s in segs if len(s)>=3]
        if not segs: continue
        ws=set(norm(H[num]).split()); sc=collections.Counter()
        for w in ws:
            if w in STOP: continue
            L=inv[b].get(w)
            if L and len(L)<900:
                for i in L: sc[i]+=math.log(20000/df[w])
        cand=[]
        for i,v in sc.most_common(40):
            tot=sum(math.log(20000/df[w]) for w in set(terf[i])) 
            cov=v/tot if tot else 0
            if v<9 or cov<.45: continue
            for si,sg in enumerate(segs):
                sh=[k(' '.join(m['toks'])) for m in sg[0] if m['toks']]; mid=[k(' '.join(m['toks'])) for lv in sg[1:-2] for m in lv if m['toks']]
                h0=any(' '+x+' ' in ent[i]['s'] for x in sh); hm=sum(' '+x+' ' in ent[i]['s'] for x in mid)/max(len(mid),1)
                if h0 and (hm>=.5 or not mid): cand.append((cov+hm+min(v,40)/40,i,si))
        if not cand: stat[b,'nolink']+=1; continue
        cand.sort(reverse=True); best=cand[0]
        sec=[c for c in cand if c[1]!=best[1] and ent[c[1]]['comp']!=ent[best[1]]['comp']]
        if sec and best[0]-sec[0][0]<.12: stat[b,'tie']+=1; continue
        link[(b,num)]=(best[1],best[2],segs)
        e=ent[best[1]]; sg=segs[best[2]]
        last=[m for m in sg[-1]]; C=e['compid']
        if C:
            ids=[m['id'] for m in last]
            if any(i in C for i in ids if i is not None): stat[b,'ok']+=1
            elif all(i is None for i in ids): stat[b,'we-unres']+=1
            else: stat[b,'DIFF']+=1; bad.append((b,num,e['comp'],e['tab'],[' '.join(m['toks'])+'='+(d.P[m['id']]['name'][:40] if m['id'] is not None else '?') for m in last],' | '.join(' '.join(m['toks']) for lv in sg for m in lv),e['t'][:120]))
pickle.dump({kk:(v[0],v[1]) for kk,v in link.items()},open('tlink.pkl','wb')); pickle.dump(bad,open('bad.pkl','wb'))
for b in ['bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah']: print(b,{x[1]:v for x,v in stat.items() if x[0]==b})
import random; random.seed(4)
for z in random.sample(bad,45): print(z)
