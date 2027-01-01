import json,gzip,csv,re,sys,collections,pickle,glob
from rapidfuzz.distance import Indel
E='/home/claude/work/ext/'; V='/home/claude/work/out/v9/'
T=re.compile(r'[\u064b-\u065f\u0670\u0640\u06d6-\u06ed\u0610-\u061a]')
def norm(s):
    s=T.sub('',s.replace('\ufdfa',' صلى الله عليه وسلم '))
    s=re.sub('[إأآٱا]','ا',s); s=s.replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي').replace('ء','')
    return s
W=re.compile(r'[\u0621-\u064a]+')
HON=re.compile(r'(صلي|صلوات) الله عليه (واله |وعلي اله )?(و سلم|وسلم)?|رضي الله (تعالي )?عن(ه|ها|هما|هم|هن)( اجمعين)?|عليه(ما|م)? (الصلاه و)?السلام|رحمه الله( تعالي)?|عز وجل|تبارك وتعالي|سبحانه وتعالي')
def words(s):
    s=HON.sub(' ',re.sub(r'\s+',' ',re.sub(r'[^\u0621-\u064a ]',' ',norm(s))))
    o=[]; 
    for w in s.split():
        if w=='و' : o.append('و'); continue
        if o and o[-1]=='و': o[-1]='و'+w
        else: o.append(w)
    return o
SHORT={'ثنا':'حدثنا','نا':'حدثنا','انا':'اخبرنا','انبا':'اخبرنا','ح':'','ابنا':'اخبرنا','انبانا':'اخبرنا','اخبرني':'اخبرنا','حدثني':'حدثنا','وحدثني':'وحدثنا','انباانا':'اخبرنا'}
def canon(ws):
    o=[]
    for w in ws:
        w=SHORT.get(w,w)
        if w: o.append(w)
    return o
def load_refs(b):
    R=[]
    m={'bukhari':'Sahih_Al-Bukhari','muslim':'Sahih_Muslim','abudawud':'Sunan_Abu-Dawud','nasai':'Sunan_Al-Nasai','tirmidhi':'Sunan_Al-Tirmidhi','ibnmajah':'Sunan_Ibn-Maja','malik':'Maliks_Muwataa','darimi':'Sunan_Al-Darimi'}
    csv.field_size_limit(1<<30)
    if b in m:
        f=glob.glob(E+'ohd/'+m[b]+'/*mufassala*.csv')[0]
        for r in csv.reader(open(f,encoding='utf-8-sig')):
            if len(r)>1: R.append(('O',r[0],r[1]))
    try:
        for h in json.load(open(E+f'faw/editions/ara-{b}1.json'))['hadiths']: R.append(('F',str(h['hadithnumber']),h['text']))
    except FileNotFoundError: pass
    for f in glob.glob(E+f"a7/db/by_book/*/{'riyad_assalihin' if b=='riyad' else b}.json"):
        for h in json.load(open(f))['hadiths']: R.append(('A',str(h['idInBook']),h['arabic']))
    if b=='mishkat_almasabih':
        for x in ['bukhari','muslim','abudawud','nasai','tirmidhi','ibnmajah','darimi','malik','riyad','ahmed']:
            if x=='ahmed':
                for h in json.load(open(E+'a7/db/by_book/the_9_books/ahmed.json'))['hadiths']: R.append(('X',x+str(h['idInBook']),h['arabic']))
            else:
                for h in mine(x): R.append(('X',x+str(h['idInBook']),h['arabic']))
        for r in csv.reader(open(glob.glob(E+'ohd/Musnad*/*mushakkala*.csv')[0],encoding='utf-8-sig')):
            if len(r)>1: R.append(('X','ahmad'+r[0],r[1]))
    return R
def mine(b):
    if b in('riyad','nawawi40'): d=json.load(open(f'/home/claude/mishkat/app/src/main/assets/book_{b}.json'))
    else: d=json.loads(gzip.open(V+b+'.json.gz').read())
    return d['hadiths']
def run(b):
    H=mine(b); R=load_refs(b)
    rw=[canon(words(r[2])) for r in R]; idx=collections.defaultdict(list)
    for i,w in enumerate(rw):
        for k in {tuple(w[j:j+3]) for j in range(len(w)-2)}: idx[k].append(i)
    out=[]; cov=[set() for _ in R]
    for h in H:
        w=canon(words(h['arabic'])); c=collections.Counter()
        for k in {tuple(w[j:j+3]) for j in range(len(w)-2)}:
            l=idx.get(k,())
            if len(l)<400:
                for i in l: c[i]+=1/len(l)
        hit=[False]*len(w); best={}; 
        for i,_ in c.most_common(60 if b=='muslim' else 14):
            ops=Indel.opcodes(w,rw[i]); m=0; runs=[]
            for o in ops:
                if o.tag=='equal' :
                    n=o.src_end-o.src_start
                    if n>=3 or (n>=1 and n/max(1,len(w))>.3):
                        for x in range(o.src_start,o.src_end): hit[x]=True
                        for x in range(o.dest_start,o.dest_end): cov[i].add(x)
                    m+=n
            s=2*m/(len(w)+len(rw[i]) or 1); src=R[i][0]
            if src not in best or s>best[src][0]: best[src]=(s,i,[tuple(o) for o in ops])
        out.append(dict(n=h['idInBook'],w=w,hit=hit,best=best))
    pickle.dump((R,rw,out,cov),open(f'/home/claude/work/audit/{b}.pkl','wb'))
    def runs(mask):
        r=[];s=None
        for i,x in enumerate(list(mask)+[True]):
            if not x and s is None: s=i
            if x and s is not None: r.append((s,i)); s=None
        return r
    un=sum(1 for o in out if o['w'] and sum(o['hit'])/len(o['w'])<.5)
    lon=[(o['n'],e-s) for o in out for s,e in runs(o['hit']) if e-s>=8]
    miss=[(R[i][0],R[i][1],e-s) for i in range(len(R)) for s,e in runs([x in cov[i] for x in range(len(rw[i]))]) if e-s>=10]
    print(b,'n',len(H),'refs',dict(collections.Counter(r[0] for r in R)),'weak',un,'extra-runs',len(lon),'ref-not-in-ours',len(miss),flush=True)
if __name__=='__main__':
    for b in sys.argv[1:]: run(b)
