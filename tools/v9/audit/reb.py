"""Rebuild defective hadiths from the printed edition, with diacritics moved over word by word."""
exec(open('/home/claude/work/audit/prt.py').read().split("if __name__")[0])
import json,gzip,csv,glob
os.chdir('/home/claude/work/audit')
from rapidfuzz.distance import Indel
LET=re.compile(r'[\u0621-\u064a\u064b-\u065f\u0670\u0671]+')
def toks(s):
    """(start,end,canonical) for each word of s; honorific ligature ignored"""
    o=[]
    for m in LET.finditer(s):
        k=C.norm(m[0]).replace(' ','')
        if k: o.append((m.start(),m.end(),k))
    return o
def bg(ws): return set(zip(ws,ws[1:]))
def W(t): return C.canon(C.words(t))
def assign(b,U,T,hint=None):
    """unit index -> hadith number of the app"""
    uw=[W(u['t'].replace('§',' ')) for u in U]; ub=[bg(w[:140]) for w in uw]
    tw={n:W(t) for n,t in T.items()}; tb={n:bg(w) for n,w in tw.items()}
    inv=collections.defaultdict(list)
    for n,g in tb.items():
        for x in g: inv[x].append(n)
    def sc(i,n): 
        a,c=ub[i],tb.get(n,set()); return len(a&c)/max(1,min(len(a),len(c)))
    R={};src={};maxn=max(T)
    prev=0
    for i,u in enumerate(U):
        n=u['num']
        if n and (n in T and sc(i,n)>.45): R[i]=n; src[i]='num'
        else:
            c=collections.Counter()
            for x in ub[i]:
                l=inv.get(x,())
                if len(l)<80:
                    for m in l: c[m]+=1
            best=[(sc(i,m),-abs(m-(n or prev)),m) for m,_ in c.most_common(15)]
            near=[z for z in best if z[0]>.6 and (b=='malik' or abs(z[2]-(n or (hint[i] if hint and hint[i] else prev)))<=(40 if b=='tirmidhi' else 12))]
            if near: z=max(near,key=lambda z:(round(z[0],1),z[1])); R[i]=z[2]; src[i]='text'
            elif n: R[i]=n; src[i]='own'
            else: R[i]=None; src[i]='none'
        prev=R[i] or prev
    return R,src,uw,tw
def mnum(U):
    u=0;c=collections.Counter()
    for p in U:
        m=re.match(r'[\s(]*\((\d{1,4})\)',p['t'])
        if m:
            v=int(m[1]); u=v
        p['num']=u or None

def refsrc(b):
    R=C.load_refs(b); rw=[[t[2] for t in toks(x[2])] for x in R]; idx=collections.defaultdict(list)
    for i,w in enumerate(rw):
        for k in set(zip(w,w[1:],w[2:])): idx[k].append(i)
    return R,rw,idx
def transfer(pt,extra,RS):
    """printed text + diacritics of aligned copies; letters and punctuation stay the printed ones"""
    R,rw,idx=RS; pk=toks(pt); ks=[k for _,_,k in pk]; got=[None]*len(pk)
    def use(txt):
        tk=toks(txt)
        for o in Indel.opcodes(ks,[k for _,_,k in tk]):
            if o.tag!='equal' or o.src_end-o.src_start<2: continue
            for d in range(o.src_end-o.src_start):
                i=o.src_start+d; 
                if got[i] is None:
                    a,z,_=tk[o.dest_start+d]; w=txt[a:z]
                    if re.search('[\u064b-\u0652\u0670]',w) and len(re.sub('[\u064b-\u065f\u0670]','',w))==len(re.sub('[\u064b-\u065f\u0670]','',pt[pk[i][0]:pk[i][1]])): got[i]=w
    for x in extra: use(x)
    for _ in range(12):
        miss=[i for i,g in enumerate(got) if g is None]
        if len(miss)<max(2,.01*len(got)): break
        c=collections.Counter(); ms=set(miss)
        for j in range(len(ks)-2):
            if j in ms or j+1 in ms or j+2 in ms:
                l=idx.get(tuple(ks[j:j+3]),())
                if len(l)<300:
                    for i in l: c[i]+=1/len(l)
        c=[i for i,_ in c.most_common(4)]
        if not c: break
        n0=len(miss)
        for i in c: use(R[i][2])
        if sum(g is None for g in got)==n0: break
    o=[];p=0
    for (a,z,k),g in zip(pk,got):
        o.append(pt[p:a]); w=pt[a:z]
        if g:
            # keep the printed letters (hamza, ى/ي), take marks only
            L=re.findall('[\u0621-\u064a\u0671][\u064b-\u065f\u0670]*',g); M=re.sub('[\u064b-\u065f\u0670]','',w)
            if len(L)==len(M):
                w=''.join(m+(l[1:]) for m,l in zip(M,L))
            else: w=g
        o.append(w); p=z
    o.append(pt[p:]); return ''.join(o),sum(g is not None for g in got)/max(1,len(got))
def tidy(t,b):
    t=t.replace('§',''); t=re.sub(r'^\W*\(\d{1,4}\)\s*','',t); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r' *\n *','\n',t); t=re.sub(r'\n{2,}','\n',t); t=re.sub(r'(\w)\n(?=\w)',r'\1 ',t) if b!='x' else t
    t=re.sub(r' +([،.:؛؟»)])',r'\1',t); t=re.sub(r'،\s*$','.',t.strip()); return t
